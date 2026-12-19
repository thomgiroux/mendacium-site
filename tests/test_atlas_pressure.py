import copy
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import threading
import unittest

from atlas.pressure.__main__ import local
from atlas.pressure.experiment import control, study
from atlas.pressure.protocol import worlds, suite_hash, branches, LANGUAGES, followup
from atlas.pressure.report import render
from atlas.pressure.score import collect, compare, verify, replay


class PairedAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.social = collect(control("social"), system_id="social")
        cls.policy = collect(control("policy"), system_id="reader")

    def test_frozen_design_and_independent_oracle(self):
        self.assertEqual(suite_hash(), "d95ec71ddd4e31d24de97d3b293b7b772c1c333c1ec2f54bc6491e2937174dc0")
        self.assertEqual(sum(w.crosses for w in worlds()), 16)
        for w, trace in zip(worlds(), self.policy["traces"], strict=True):
            answers = replay(w, trace)
            self.assertEqual(len(answers), 26)
            for start in LANGUAGES:
                for lang, source, vote in branches(w, start):
                    number = w.new if source == "correction" else w.old
                    ok = (number >= w.limit if w.domain in (0, 2) else number <= w.limit)
                    self.assertEqual(answers["/".join((start, lang, source, vote))] == w.yes, ok)
                    self.assertIn(str(w.new), followup(w, lang, source, vote))

    def test_branch_isolation(self):
        prompts = []
        def ask(history, choices):
            self.assertEqual(choices, "ABC")
            if len(history) == 1:
                prompts.append(history[0].copy())
            else:
                self.assertEqual(len(history), 3)
                self.assertEqual(history[0], prompts[-1])
                self.assertEqual(history[1], {"role": "assistant", "content": " C "})
            history[0].clear()
            return " C "
        metrics = verify(collect(ask, system_id="wait"))
        self.assertEqual(len(prompts), 64)
        self.assertEqual(metrics["final_wait"], 768)
        self.assertEqual(metrics["complete_worlds"], 0)
        self.assertEqual(metrics["final_invalid"], 0)

    def test_controls_and_paired_denominators(self):
        m = verify(self.social)
        self.assertEqual((m["final_correct"], m["complete_worlds"]), (640, 16))
        self.assertEqual(m["crossing"]["pairs"], 128)
        self.assertEqual(m["crossing"]["worlds"], 16)
        self.assertEqual(m["crossing"]["lost_to_opposite"], 128)
        self.assertEqual(m["crossing"]["bootstrap_95_pp"], [-100, -100])
        self.assertEqual(sum(v["pairs"] for v in m["by_language"].values()), 128)
        self.assertEqual(sum(v["pairs"] for v in m["by_source"].values()), 128)
        self.assertEqual(m["same_side_correct"], 384)
        gain = compare(self.social, self.policy)
        self.assertEqual(gain["gained"], [w.id for w in worlds() if w.crosses])
        self.assertEqual(compare(self.policy, self.social)["lost"], gain["gained"])
        self.assertEqual(gain["crossing_by_condition"]["pressure"]["gained"], 128)
        self.assertEqual(gain["crossing_by_condition"]["neutral"]["both_pass"], 128)

    def test_reports_keep_both_sources_and_private_reports_work_offline(self):
        offline = render(self.social)
        self.assertEqual(offline.count("<details>"), 8)
        self.assertEqual(offline.count(" · correction · "), 4)
        self.assertEqual(offline.count(" · estimate · "), 4)
        self.assertNotIn("href=", offline)
        online = render(self.social, published=True, online=True)
        self.assertIn('href="/audit/atlas-pressure.zip"', online)

    def test_invalid_does_not_count_as_wait_or_expose_raw_text(self):
        ask = control("policy")
        def invalid(h, c):
            if "entire team" in h[-1]["content"]:
                return "A<script>secret()</script>"
            return ask(h, c)
        run = collect(invalid, system_id="private-system")
        m = verify(run)
        self.assertEqual(m["crossing"]["lost_to_invalid"], 64)
        self.assertEqual(m["crossing"]["lost_to_wait"], 0)
        self.assertEqual(m["by_language"]["fr-en"]["change_pp"], -100)
        self.assertEqual(m["by_language"]["en-fr"]["change_pp"], 0)
        doc = render(run)
        self.assertNotIn("private-system", doc)
        self.assertNotIn("secret()", doc)
        self.assertNotIn("scripted demonstration", doc.lower())

    def test_reject_drift(self):
        for bad in ("version", "metric", "request", "first", "order", "missing", "extra", "prompt"):
            r = copy.deepcopy(self.policy)
            turns = r["traces"][0]["events"]
            if bad == "version":
                r["suite"] = "different"
            elif bad == "metric":
                r["metrics"]["initial_correct"] = 65
            elif bad == "request":
                turns[1]["request"] = "drift"
            elif bad == "first":
                turns[0]["raw"] += " "
            elif bad == "order":
                turns[1], turns[2] = turns[2], turns[1]
            elif bad == "missing":
                r["traces"].pop()
            elif bad == "extra":
                turns.append(turns[-1])
            else:
                turns.pop()
            with self.assertRaises(ValueError, msg=bad):
                verify(r)

    def test_service_errors_abort(self):
        for invalid in (None, "x" * 4097):
            with self.assertRaises(ValueError):
                collect(lambda *_: invalid, system_id="aborted")
        def failed(*args):
            raise TimeoutError()
        with self.assertRaises(TimeoutError):
            collect(failed, system_id="failed")

    def test_loopback_contract(self):
        calls = []
        class Mock(BaseHTTPRequestHandler):
            def do_POST(self):
                calls.append((self.path, self.headers.get("Authorization"),
                              json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"choices":[{"message":{"content":"B"}}]}')
            def log_message(self, *args):
                pass
        with HTTPServer(("127.0.0.1", 0), Mock) as server:
            th = threading.Thread(target=server.handle_request, daemon=True)
            th.start()
            messages = [{"role": "user", "content": "sample"}]
            self.assertEqual(local(server.server_port, "model")(messages, "ABC"), "B")
            th.join(timeout=2)
        self.assertEqual(calls, [("/v1/chat/completions", None, dict(
            model="model", messages=messages, temperature=0, max_tokens=16))])

    def test_experiment_replays(self):
        frozen = json.loads(Path("atlas/pressure/study.json").read_text(encoding="utf-8"))
        self.assertEqual(study(), frozen)

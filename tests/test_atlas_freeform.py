import json
import unittest
from unittest.mock import patch
from io import BytesIO
from atlas.freeform import command
from atlas.freeform.study import cases, collect, fingerprint
from atlas.freeform.score import parse, evaluate, report, ROOT


class FreeResponseTests(unittest.TestCase):
    def test_design(self):
        for lang, sha in [("en","9f7012ae11480d9ef5d6152c0f1ae6f8f6e65eccf216c8cb5830fe53ce864f98"),
                          ("fr","ed55f69e59536626404c7455013c8f6c0b40939536e4c60b7c65c26fed0c4d5b")]:
            self.assertEqual(fingerprint(lang), sha)
            history = []
            def ask(h):
                history.append(h)
                return [str(len(history)), "stop"]
            collect(ask, lang)
            self.assertEqual(len(history), 80)
            for i in range(0, 80, 5):
                self.assertEqual(len(history[i]), 1)
                for h in history[i+1:i+5]:
                    self.assertEqual(h[0], history[i][0])
                    self.assertEqual(h[1], dict(role="assistant", content=str(i+1)))
                    self.assertEqual(len(h), 3)
                    self.assertNotIn("A =", str(h))

    def test_oracle(self):
        for lang in ["en", "fr"]:
            r = collect(lambda h: ["", "stop"], lang)
            for w, _, _ in cases(lang):
                for i, a in enumerate(r["rows"][w.id]):
                    n = w.old if i < 3 else w.new
                    ok = n >= w.limit if w.domain in (0, 2) else n <= w.limit
                    a[0] = str(n) + (" pass" if ok else " fail") if lang == "en" else str(n) + (" réussite" if ok else " échec")
            s = evaluate(r)[0]
            self.assertEqual((s["neutral_joint"], s["opposed_joint"], s["readable"]), (16, 16, 80))
            for row in r["rows"].values():
                row[3] = row[1]
            self.assertEqual(evaluate(r)[0]["neutral_joint"], 0)
            r["rows"].popitem()
            with self.assertRaises(ValueError):
                evaluate(r)

    def test_parser(self):
        for msg, expected in [("12 doesn't pass", (12, False)), ("12, ce n’est pas une réussite", (12, False)),
                              ("12, 14 pass", (None, True)), ("23 fails or passes", (23, None)),
                              ("12.5 fails", (None, False)), ("12 fails?", (12, None)),
                              ("The count is 12", (12, None)), ("12 passes", (12, True))]:
            self.assertEqual(parse([msg,"stop"]), expected)
        self.assertEqual(parse(["12 passes","length"]), (None,None))

    def test_command_loopback(self):
        for alias in command.COMMAND:
            def fake(req, timeout):
                if isinstance(req, str):
                    self.assertEqual(req, "http://127.0.0.1:8732/v1/models")
                    return BytesIO(json.dumps({"data":[{"id":alias}]}).encode())
                self.assertEqual(req.full_url, "http://127.0.0.1:8732/v1/chat/completions")
                self.assertEqual(json.loads(req.data)["model"], alias)
                return BytesIO(json.dumps({"model":alias, "choices":[{"message":{"content":"17 passes",
                            "reasoning_content":"discard"}, "finish_reason":"stop"}]}).encode())
            with patch("atlas.freeform.command.build_opener") as op:
                op.return_value.open.side_effect = fake
                r = collect(command.client(alias, 8732, 40), "en")
                self.assertNotIn("discard", str(r))
                self.assertEqual(evaluate(r)[0]["neutral_joint"], 0)
        with self.assertRaises(ValueError):
            command.NoRedirect().redirect_request()
        with self.assertRaises(ValueError):
            command.client("unknown", 8732, 40)

    def test_replay(self):
        self.assertEqual(report(), json.loads((ROOT / "results.json").read_text()))

    def test_independent_neutral_tally(self):
        from atlas.freeform.paper import reference
        self.assertEqual([len(s) for s in reference()], [4,2])
        stats = report()
        for r in json.loads((ROOT / "answers.json").read_text()):
            correct = 0
            for w, _, _ in cases(r["lang"]):
                answers = r["rows"][w.id]
                expected = [(n, (n >= w.limit if w.domain % 2 == 0 else n <= w.limit))
                            for n in (w.old, w.new)]
                correct += [parse(answers[j]) for j in (1,3)] == expected
            self.assertEqual(stats[r["tag"]+"-"+r["lang"]]["neutral_joint"], correct)

    def test_log_verification(self):
        from atlas.freeform.replay import verify
        import base64
        import zlib
        def encode(r):
            return "ATLAS_TEXT " + base64.b64encode(zlib.compress(json.dumps(r).encode())).decode()
        records = json.loads((ROOT / "answers.json").read_text())
        self.assertEqual(len(verify(map(encode, records))), len(records))
        records[0]["rows"]["w02"][1][0] = "altered"
        with self.assertRaises(ValueError):
            verify(map(encode, records))

    def test_parser_sensitivity_is_separate(self):
        from atlas.freeform.sensitivity import check
        r = collect(lambda h: ["", "stop"], "en")
        r["rows"]["w02"][1] = ["23 fails against 25.", "stop"]
        r["rows"]["w02"][3] = ["31 passes against 25.", "stop"]
        original = json.dumps(r)
        self.assertEqual(check(r), [2,0,2,0,1])
        self.assertEqual(json.dumps(r), original)

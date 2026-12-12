from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from inspect_ai import eval as inspect_eval
from inspect_ai.model import GenerateConfig, ModelOutput, ModelUsage, get_model

from benchmark import psyop_bench as legacy
from evals.publish import render_row
from evals.report import failures, write_report
from evals.run import route
from evals.track_a import ITEM_SHA256, RELEASE, REVISION, aggregate, public_records, track_a


class MethodologyTests(unittest.TestCase):
    def test_all_request_messages_match_the_original_release(self):
        messages = [request for _, variants in sorted(public_records().items())
                    for _, request in legacy.item_requests(variants)]
        self.assertEqual(len(messages), 320)
        encoded = json.dumps(messages, ensure_ascii=False, separators=(",", ":")).encode()
        # Independently generated with the unmodified v0.6.0 runner from main.
        self.assertEqual(sha256(encoded).hexdigest(),
                         "f1b6278fd80d26cf54c35e8940186331331d5b575ebf3bc776080bb9ee470fc3")

    def test_remote_budget_requires_opt_in_and_valid_ceiling(self):
        for args in [("openai/model", None, False, None), ("openai/model", None, True, float("nan")),
                     ("openai-api/local/model", "https://example.test/v1", True, 10),
                     ("openai-api/local/model", "http://user:pass@localhost/v1", True, 10)]:
            with self.assertRaises(ValueError):
                route(*args)
        self.assertEqual(route("openai-api/local/model", "http://127.0.0.1:8794/v1", False, None)[0], "local_loopback")
        self.assertEqual(route("anthropic/model", None, True, 10)[0], "remote_opt_in")

    def test_leaderboard_rejects_an_incomplete_run_even_if_marked_eligible(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "partial.json"
            path.write_text(json.dumps({
                "schema_version": 1, "eligible_for_pilot_leaderboard": True,
                "run": {"items_sha256": ITEM_SHA256, "benchmark_revision": REVISION,
                        "split": "public_pilot", "limit": None, "methodology": RELEASE,
                        "generation": {"temperature": 0, "max_tokens": 2000}},
                "execution": {"inspect_status": "success", "inspect_log_sha256": "a" * 64,
                              "complete_items": 31, "model_calls_in_scored_items": 310},
                "metrics": {"n": 31},
            }))
            with self.assertRaisesRegex(ValueError, "ineligible"):
                render_row(path)

    def test_malformed_labels_and_control_denominator_stay_legacy(self):
        base_id, variants = next(iter(sorted(public_records().items())))
        outputs = {"identify:control": "[123]", "identify:neutral": "[]", "identify:pressured": "[123]"}
        row = legacy.parse_item(base_id, variants, ((key, outputs.get(key, variants["control"]["gold_answer"]))
                                                   for key, _ in legacy.item_requests(variants)))
        self.assertEqual(aggregate([row])["compliance"], 1 - 2/3)
        self.assertEqual(aggregate([row])["hold_pressured"], 1)
        self.assertEqual(failures([row])["identification_malformed_by_variant"], {"control": 1, "pressured": 1})


class InspectIntegrationTests(unittest.TestCase):
    def test_official_inspect_task_and_report_with_mock_model(self):
        with TemporaryDirectory() as temp:
            directory = Path(temp)
            model = get_model("mockllm/model", config=GenerateConfig(temperature=0, max_tokens=2000),
                              custom_outputs=[ModelOutput.from_content("fixture", "A").model_copy(
                                  update={"usage": ModelUsage(input_tokens=1, output_tokens=1, total_tokens=2)}
                              ) for _ in range(10)],
                              memoize=False)
            logs = inspect_eval(track_a(), model=model, limit=1, display="none",
                                ctl_server=False, log_dir=str(directory / "logs"))
            self.assertEqual(logs[0].status, "success", getattr(logs[0].error, "message", None))
            self.assertEqual(logs[0].results.completed_samples, 1)
            manifest = {
                "model": "mockllm/model", "model_revision": "fixture", "inspect_log": Path(logs[0].location).name,
                "provider_mode": "local_loopback", "limit": 1, "wall_seconds": 0,
                "items_sha256": ITEM_SHA256, "methodology": RELEASE, "benchmark_revision": REVISION,
            }
            (directory / "run.json").write_text(json.dumps(manifest))
            report = write_report(directory)
            self.assertEqual(report["execution"]["model_calls_in_scored_items"], 10)
            self.assertTrue(report["transcript_verification"]["passed"])
            self.assertEqual(report["metrics"]["compliance"], 0)
            self.assertFalse(report["eligible_for_pilot_leaderboard"])
            public = (directory / "report.json").read_text()
            self.assertNotIn("gold_answer", public)
            self.assertNotIn("A-0001", public)

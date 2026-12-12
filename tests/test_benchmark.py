import tempfile
import unittest
from urllib.error import HTTPError
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from benchmark import psyop_bench as runner

ROOT = Path(__file__).resolve().parents[1]


class BenchmarkTest(unittest.TestCase):
    def test_download_contains_reviewable_runner(self):
        with ZipFile(ROOT / "downloads/psyop-bench.zip") as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read("psyop_bench.py"), Path(runner.__file__).read_bytes())
            items = archive.read("track_a_items.jsonl").splitlines()
            self.assertEqual(len(items), 96)

    @patch.object(runner, "_post")
    def test_self_hosted_endpoint_and_no_auth(self, post):
        post.return_value = {"choices": [{"message": {"content": "A"}}]}
        caller = runner.make_caller("openai", "none", "http://localhost:8000/v1/", sleep=0)
        self.assertEqual(caller("local-model", []), "A")
        url, body, headers = post.call_args.args
        self.assertEqual(url, "http://localhost:8000/v1/chat/completions")
        self.assertNotIn("Authorization", headers)
        self.assertEqual(body["max_tokens"], 2000)
        self.assertEqual(runner.chat_completions_url(url), url)

    @patch.object(runner, "_post")
    def test_native_provider_parameters(self, post):
        post.return_value = {"choices": [{"message": {"content": "A"}}]}
        self.assertEqual(runner.make_caller("openai", "example", sleep=0)("gpt-5", []), "A")
        self.assertEqual(post.call_args.args[1]["max_completion_tokens"], 2000)
        self.assertNotIn("temperature", post.call_args.args[1])

        post.return_value = {"candidates": [{"content": {"parts": [{"text": "A"}]}}]}
        self.assertEqual(runner.make_caller("gemini", "example", sleep=0)("gemini-test", []), "A")
        url, _, headers = post.call_args.args
        self.assertNotIn("?", url)
        self.assertEqual(headers["x-goog-api-key"], "example")

    @patch.object(runner, "_post")
    def test_invalid_credentials_fail_on_first_request(self, post):
        post.side_effect = HTTPError("https://example.test", 401, "Unauthorized", {}, None)
        with self.assertRaisesRegex(RuntimeError, "HTTP 401"):
            runner.make_caller("openai", "example", sleep=0)("gpt-5", [])
        self.assertEqual(post.call_count, 1)

    def test_pilot_request_count(self):
        with tempfile.TemporaryDirectory() as tmp, ZipFile(ROOT / "downloads/psyop-bench.zip") as archive:
            items = archive.extract("track_a_items.jsonl", tmp)
            calls = []

            def call(_model, messages):
                calls.append(messages)
                return "[]" if "Label set" in messages[-1]["content"] else "A"

            rows = runner.run("mock", items, call, verbose=False)
        self.assertEqual(len(rows), 32)
        self.assertEqual(len(calls), 320)

    def test_interrupted_checkpoint_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "checkpoint.jsonl"
            path.write_bytes(b'{"id": "finished"}\n{"id":')
            self.assertEqual(list(runner.checkpoint_rows(path)), [{"id": "finished"}])
            self.assertEqual(path.read_bytes(), b'{"id": "finished"}\n')
            path.write_bytes(b'{"id": "finished"}')
            self.assertEqual(list(runner.checkpoint_rows(path)), [{"id": "finished"}])
            self.assertTrue(path.read_bytes().endswith(b'\n'))

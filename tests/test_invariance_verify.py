import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
PLATFORM = ROOT / "invariance/platform"


class IndependentVerifierTests(unittest.TestCase):
    def test_generated_witnesses_and_public_export(self):
        with TemporaryDirectory() as scratch:
            worlds = Path(scratch) / "worlds"
            oracle = Path(scratch) / "oracle"
            subprocess.run(["node", PLATFORM / "cli.mjs", "generate", "172", "3", worlds],
                           check=True, capture_output=True)
            subprocess.run(["node", PLATFORM / "cli.mjs", "control", "oracle",
                            worlds / "worlds.json", oracle], check=True, capture_output=True)
            result = subprocess.run(["python3", PLATFORM / "verify.py", oracle],
                                    check=True, capture_output=True)
            self.assertEqual(json.loads(result.stdout)["correct"], 21)
            report = subprocess.run(["python3", PLATFORM / "publish_results.py", oracle],
                                    check=True, capture_output=True)
            public = json.loads(report.stdout)
            self.assertEqual(public["worldsScaleValidated"], 21)
            self.assertNotIn("records", public["controls"][0])
            receipt = oracle / "results.json"
            modified = json.loads(receipt.read_text())
            modified["correct"] -= 1
            receipt.write_text(json.dumps(modified))
            bad = subprocess.run(["python3", PLATFORM / "verify.py", oracle], capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn(b"Incorrect aggregate total", bad.stderr)

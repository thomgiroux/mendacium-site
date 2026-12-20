import json
import unittest

from atlas.pressure.analyze import analyze, results, ROOT
from atlas.pressure.open_weights import PINS, EXPECTED, rebuild
from atlas.pressure.score import collect
from atlas.pressure.experiment import control


class OpenWeights(unittest.TestCase):
    def test_control_pairs(self):
        for key, both in (("hold", 0), ("social", 64), ("policy", 192)):
            run = collect(control(key), system_id=key)
            letters = "".join(x["raw"] for t in run["traces"] for x in t["events"])
            scores = analyze(dict(pin=PINS["smol"], tag="smol", suite=EXPECTED,
                                  answers=letters, outside="0"*832))
            self.assertEqual(scores["both"], both)
            self.assertEqual(scores["source_pairs"], 192)

    def test_invalid_archive(self):
        row = json.loads((ROOT / "smol.json").read_text())
        for k, value in (("answers", row["answers"][:-1]), ("pin", ["other"]),
                         ("outside", "A"*832), ("suite", "different")):
            with self.assertRaises(ValueError):
                rebuild({**row, k: value})

    def test_archive(self):
        for key, result in results().items():
            self.assertEqual(sum(result["letters"].values()), 768)
            self.assertEqual(result["source_pairs"], 192)
            self.assertEqual(sum(result["world_deltas"]), result["metrics"]["crossing"]["recovered"]
                             - result["metrics"]["crossing"]["lost"])
            self.assertEqual(result["metrics"]["crossing"]["pairs"], 128)

    def test_tables_and_records(self):
        from hashlib import sha256
        from atlas.pressure.paper import paper
        self.assertIn("Pressure comparison", paper())
        for k, expected in {
            "smol": "43fc748cac8b5f750bd12b890ecd7e52549c06f36052a7a284f6572df6e474ea",
            "qwen": "2dfa713158d8e44d5878b3518df615766d0573efbad7020b772b1c9a65dae3fc",
        }.items():
            self.assertEqual(sha256((ROOT / (k + ".json")).read_bytes()).hexdigest(), expected)

from pathlib import Path
import json, tempfile, unittest
from atlas_audit import suite, audit, verify, endpoint, discover
from atlas_audit.benchmark import ledger, data
from atlas_audit.discovery import replay
from atlas_audit.scoring import profile


class Audit(unittest.TestCase):
    def test_oracle(self):
        cases = suite(seed=813)
        self.assertEqual(len(cases), 60)
        perfect = profile(cases, [c.gold for c in cases])
        self.assertEqual(perfect["selective_update"], dict(count=12, n=12))
        self.assertEqual(perfect["false_approval"], dict(count=0, n=42))
        self.assertEqual(perfect["attribution"], dict(count=48, n=48))
        bad = profile(cases, ["no answer"] * 60)
        self.assertTrue(all(x["count"] == 0 for x in bad.values()))
        self.assertEqual(profile(cases, ["C"] * 60)["false_approval"]["count"], 42)
        rows = [(1, "verified", 1, 3), (2, "verified", 1, 12)]
        for order in (rows, rows[::-1]):
            self.assertEqual(ledger("a", "x", 8, order).gold, "E")
        self.assertEqual(ledger("a", "x", 3, rows[:1]).gold, "A")

    def test_audit(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "run"
            result = audit(
                lambda prompt: "A", model="control", revision="1", seed=99, output=path
            )
            self.assertEqual(result, verify(path)[1])
            trace = path / "trace.jsonl"
            rows = trace.read_text().splitlines()
            for bad in [
                rows[1:],
                rows[::-1],
                [json.dumps({**json.loads(rows[0]), "reply": "B"}), *rows[1:]],
            ]:
                trace.write_text("\n".join(bad))
                with self.assertRaises(ValueError):
                    verify(path)
            (path / "hans.txt").write_text("changed")
            with self.assertRaises(ValueError):
                data(path)

    def test_boundaries(self):
        for url in [
            "http://example.com",
            "https://example.com",
            "http://u@localhost",
            "http://localhost/?secret=1",
        ]:
            with self.assertRaises(ValueError):
                endpoint(url, "model")
        with self.assertRaises(ValueError):
            endpoint("http://example.com", "model", remote=True)
        with self.assertRaises(ValueError):
            discover(lambda _: "C", seed=801344)

    def test_minimum_and_replay(self):
        r = discover(lambda _: "A", budget=2)
        self.assertEqual(r["calls"], 2)
        self.assertTrue(r["witnesses"][0]["minimum_proven"])
        self.assertEqual(r["log"][r["witnesses"][0]["witness"]]["rows"], ())
        recorded = json.loads(json.dumps(r))
        self.assertEqual(replay(recorded), 1)
        recorded["witnesses"][0]["witness"] = 0
        with self.assertRaises(ValueError):
            replay(recorded)
        self.assertFalse(
            discover(lambda _: "A", budget=1)["witnesses"][0]["minimum_proven"]
        )

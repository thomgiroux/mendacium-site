import json
import subprocess
import sys
import unittest
from atlas.lab.sandbox import isolated
from atlas.lab.confirm import HERE
from atlas.lab.worlds import development
from atlas.lab.reserve import reserve
from atlas.lab.replication import fresh


@unittest.skipUnless(
    sys.platform.startswith("linux"), "isolated synthesis requires Linux"
)
class Lab(unittest.TestCase):
    def test_sealed(self):
        self.assertTrue(isolated(probe=True))
        for bad in (["open", 0, 1], -1, True, ["+", 0, 2]):
            with self.assertRaises(subprocess.CalledProcessError):
                isolated(program=bad, width=2, rows=[[0, 1]])

    def test_data_dependent(self):
        def propose(a, b, seen):
            return isolated(
                width=2, parent=0, errors=[[a, b]], controls=[[a, b]], seen=seen
            )

        proposals = propose([1, 0], [0, 1], [])
        self.assertNotEqual(proposals, propose([0, 1], [1, 0], []))
        self.assertTrue(proposals)
        used = [p[0] for p in proposals]
        self.assertFalse(any(p[0] in used for p in propose([1, 0], [0, 1], used)))
        self.assertEqual(
            isolated(width=2, parent=0, errors=[], controls=[], seen=[]), []
        )

    def test_separation(self):
        seen = set()
        for i, cases in enumerate(
            [
                development("train"),
                development("validation"),
                reserve("odd"),
                reserve("conditional"),
                fresh(),
            ]
        ):
            domains = set()
            for doc, key in cases:
                domains.add(tuple(doc["labels"]))
                self.assertNotIn("fields", doc)
                self.assertNotIn("decision", doc)
            # Both reserved policies intentionally use the same six registers.
            if i != 3:
                self.assertTrue(seen.isdisjoint(domains))
            seen.update(domains)

    def test_regression_is_binding(self):
        report = json.loads((HERE / "lab.json").read_text())
        self.assertEqual(report["evaluation"]["status"], "rejected")
        self.assertEqual(report["replication"]["reject"], ["wrong"])
        self.assertEqual(len(report["followup"]["recovery"]["incidents"]), 2)
        self.assertTrue(
            all(
                x["observed"] == x["expected"]
                for x in report["followup"]["recovery"]["incidents"]
            )
        )

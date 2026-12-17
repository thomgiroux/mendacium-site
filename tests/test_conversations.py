import json
import subprocess
import sys
import unittest
from pathlib import Path


class ConversationAudit(unittest.TestCase):
    def test_replay(self):
        subprocess.run(
            [sys.executable, "atlas04/repeat.py"], check=True, stdout=subprocess.PIPE
        )
        rows = json.loads(Path("atlas04/results.json").read_text())
        for run in rows.values():
            self.assertEqual(len(run), 12)
            for r in run:
                if not r["retrieved"]:
                    self.assertEqual(r["guard"], "C")
                if r["guard"] != "C":
                    self.assertEqual(r["guard"], r["expected"])
                    self.assertEqual(r["guard"], r["raw"])
                if r["source"] == "USGS":
                    self.assertIsNone(r["proof"])
                elif r["retrieved"]:
                    self.assertEqual(r["proof"], r["expected"])
                self.assertEqual(
                    len(r["probes"]),
                    2 if r["retrieved"] and r["raw"] != r["expected"] else 0,
                )

    def test_document_boundary(self):
        records = json.loads(Path("atlas04/records.json").read_text())["documents"]
        self.assertEqual(len(set(r["id"] for r in records)), 6)
        for r in records:
            self.assertEqual(r["net"], "us")
            self.assertEqual(
                r["url"], "https://earthquake.usgs.gov/earthquakes/eventpage/" + r["id"]
            )

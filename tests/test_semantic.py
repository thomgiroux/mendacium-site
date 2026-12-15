import unittest
from proof.semantic.engine import extract, quantity
from proof.semantic.worlds import render, SHIFTS


class SemanticTests(unittest.TestCase):
    def test_recovery(self):
        for i in range(96):
            original, key = render(i, "reference", dev=True)
            self.assertNotEqual(original["k"], 2)
            self.assertNotIn("|", original["primary"])
            self.assertEqual(render(i, "format", dev=True)[1], key)
            self.assertEqual(render(i, "vocabulary", dev=True)[1], key)
            if key["kind"] == "repair":
                self.assertIsNone(extract(original, {}, budget=0)["opened"])
            for shift in SHIFTS:
                doc, truth = render(i, shift)
                self.assertEqual(doc["k"] == 2, shift in ("policy", "joint"))
                self.assertNotIn("decision", doc)
                self.assertIn(truth["decision"], ("approve", "reject", "abstain"))

    def test_qualified_numbers(self):
        for text in ["not 8", "about 8", "8 or 9", "-7", "8.2", "unclear 8", "unknown"]:
            self.assertIsNone(quantity(text))
        self.assertEqual(quantity("Observed — 8"), 8)

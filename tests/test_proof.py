from pathlib import Path
import json
import unittest

from proof.design import generate


class ProofTests(unittest.TestCase):
    def test_holdout_and_reference(self):
        dev = list(generate(704, False))
        held = list(generate(91537, True))
        self.assertEqual(sum(entry["recover"] for _, entry in held), 8)
        self.assertEqual(len(held), 24)
        self.assertTrue(all("Official" not in str(doc["lines"]) for doc, _ in held))
        self.assertTrue(all("clerk" not in str(doc["lines"]) for doc, _ in dev))

    def test_independent_checker(self):
        try:
            from proof.verify import verify
        except ModuleNotFoundError as exc:
            if exc.name != "cryptography":
                raise
            self.skipTest("Optional cryptography dependency")
        example = json.loads((Path(__file__).parents[1] / "proof/example.json").read_text())
        keys = [bytes.fromhex(example[name]) for name in ("issuer", "signer")]
        args = [example["doc"], example["signature"], example["receipt"]]
        self.assertTrue(verify(*args, *keys))
        self.assertFalse(verify(*args, *reversed(keys)))
        example["receipt"]["proof"]["decision"] = "approve"
        self.assertFalse(verify(*args, *keys))

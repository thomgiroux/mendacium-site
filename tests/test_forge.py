import json, tempfile, unittest, subprocess
from pathlib import Path
from forge.audit import audit, sha
from forge.study import generate
from forge.__main__ import run


class Forge(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.train = self.root / "train.jsonl"
        self.test = self.root / "test.jsonl"
        self.ref = self.root / "ref.jsonl"
        self.row = dict(
            chunk_id="private-123",
            text="Private words one two three four five six seven eight nine ten eleven twelve",
            label="none",
            confidence=0.9,
            annotator_model="local",
            source_id="ref",
        )
        self.train.write_text(json.dumps(self.row) + "\n")
        self.test.write_text(
            json.dumps(
                {
                    **self.row,
                    "text": self.row["text"].upper() + "!",
                    "label": "gaslighting",
                }
            )
            + "\n"
        )
        self.ref.write_text(
            json.dumps(dict(id="ref", text=self.row["text"][14:])) + "\n"
        )

    def test_private(self):
        out = self.root / "out"
        before = sha(self.train)
        run(out, [("train", self.train), ("test", self.test)], self.ref)
        self.assertEqual(before, sha(self.train))
        self.assertEqual(
            json.loads((out / "experiment.json").read_text()),
            json.loads(Path("forge/experiment.json").read_text()),
        )
        self.assertEqual(
            (out / "report.md").read_text(), Path("forge/report.md").read_text()
        )
        report = json.loads((out / "audit.json").read_text())
        for k in [
            "cross_split_id",
            "cross_split_text",
            "conflicting_text_labels",
            "public_benchmark_12word_overlap",
            "public_benchmark_source_id_overlap",
        ]:
            self.assertGreater(report["counts"][k], 0)
        self.assertEqual(report["valid_train_annotations"]["gaslighting"], 0)
        probes = json.loads((out / "review.json").read_text())
        self.assertTrue(any(r["review_for"] == "gaslighting" for r in probes))
        for path in out.rglob("*"):
            if path.is_file():
                self.assertNotIn("Private words", path.read_text())
                self.assertNotIn("private-123", path.read_text())
        with self.assertRaises(FileExistsError):
            run(out)

    def test_mixed(self):
        data = [
            dict(id="one", text="note", labels=["none", "doubt"], split="train"),
            dict(id="one", text="note", labels=["doubt"], split="test"),
            {},
            None,
        ]
        self.train.write_text("\n".join(map(json.dumps, data)) + "\n{bad")
        result = audit([("mixed", self.train)])
        self.assertEqual(result["counts"]["invalid_record"], 2)
        self.assertEqual(result["counts"]["cross_split_id"], 1)
        self.assertEqual(result["counts"]["none_combined_with_tactic"], 1)
        self.assertFalse(result["valid_train_annotations"])

    def test_independent(self):
        rows = list(generate())
        groups = lambda s: {r["group"] for r in rows if r["split"] in s}
        self.assertTrue(
            groups(["base", "extra", "target"]).isdisjoint(
                groups(["novel", "transfer"])
            )
        )
        self.assertTrue(groups(["transfer"]).isdisjoint(groups(["novel"])))
        rows[0]["label"] = "wrong"
        with self.assertRaises(subprocess.CalledProcessError):
            subprocess.run(
                ["node", "forge/fit.mjs", "fit"],
                input=json.dumps(rows).encode(),
                capture_output=True,
                check=True,
            )

    def test_parquet(self):
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError:
            self.skipTest("optional pyarrow")
        path = self.root / "sample.parquet"
        pq.write_table(pa.Table.from_pylist([self.row]), path)
        self.assertEqual(
            audit([("train", self.train)])["counts"], audit([("train", path)])["counts"]
        )

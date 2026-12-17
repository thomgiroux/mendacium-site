import unittest, json, tempfile
from pathlib import Path
from unittest.mock import patch
from forge import qa
from forge.notebook import notebook
from provenance_agent.audit import COMMON


class QA(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.out = self.root / "result"
        self.files = qa.demo(self.root / "in")

    def test_notebook(self):
        self.assertEqual(set(qa.LABELS), COMMON | {"none"})
        self.assertEqual(len(qa.LABELS), 14)
        self.assertEqual(notebook(), Path("forge/Forge_QA.ipynb").read_text())
        scope = {"__name__": "__main__"}
        with (
            patch("socket.socket.connect", side_effect=AssertionError),
            patch("builtins.print"),
        ):
            for cell in json.loads(notebook())["cells"]:
                if cell["cell_type"] == "code":
                    self.assertFalse(cell["outputs"])
                    exec("".join(cell["source"]), scope)
        r = scope["result"]
        self.assertEqual(r["agreement"][0]["kappa"], 0.4)
        self.assertEqual(r["counts"]["ledger_without_valid"], 1)
        self.assertEqual(r["counts"]["valid_without_ledger"], 1)
        self.assertEqual(r["issues"]["split_overlap_src"], 4)
        self.assertEqual(r["issues"]["malformed_batch"], 1)
        self.assertEqual(sum(x["gold_n"] for x in r["groups"]["language"]), 2)

    def test_checkpoint(self):
        orig = qa.ingest

        def fail(db, i, s, p):
            orig(db, i, s, p)
            if i == 3:
                raise InterruptedError()

        with patch.object(qa, "ingest", fail):
            with self.assertRaises(InterruptedError):
                qa.audit(self.files, self.out)
        with patch.object(qa, "ingest", wraps=orig) as spy:
            r = qa.audit(self.files, self.out)
            self.assertEqual(spy.call_args_list[0].args[1], 3)
        self.assertEqual(r, qa.audit(self.files, self.out))
        self.assertEqual(r["counts"]["outputs"], 7)
        Path(self.files[0]["path"]).write_text("{}")
        with self.assertRaises(ValueError):
            qa.audit(self.files, self.out)

    def test_duplicate(self):
        with open(self.files[3]["path"], "a") as f:
            f.write(
                json.dumps(
                    dict(
                        chunk_id="a",
                        label="ad_hominem",
                        confidence=0.9,
                        annotator_model="gemini",
                    )
                )
                + "\n{"
            )
        r = qa.audit(self.files, self.out)
        self.assertEqual(r["agreement"][0]["n"], 2)
        self.assertEqual(r["issues"]["inconsistent_label"], 2)
        self.assertEqual(r["issues"]["invalid_row_or_id"], 1)

    def test_batch(self):
        row = dict(n=1, label="none", confidence=0.9)
        self.assertTrue(qa.batch_ok(json.dumps([row]), 1))
        for a in [
            [row, row],
            [dict(row, confidence=True)],
            [dict(row, confidence=float("nan"))],
            [dict(row, n=0)],
        ]:
            self.assertFalse(qa.batch_ok(json.dumps(a), len(a)))

    def test_parquet(self):
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError:
            self.skipTest("optional pyarrow")
        baseline = qa.audit(self.files, self.out)
        for i in [0, 1, 3]:
            p = Path(self.files[i]["path"])
            pq.write_table(
                pa.Table.from_pylist(list(qa.read(p))), p.with_suffix(".parquet")
            )
            self.files[i]["path"] = str(p.with_suffix(".parquet"))
        result = qa.audit(self.files, self.root / "alt")
        for key in ["counts", "groups", "agreement", "issues"]:
            self.assertEqual(result[key], baseline[key])

import unittest
from atlas.run import manifest, decision, dataset, propose
from atlas.worlds import oracle
from atlas.scope.study import scope, fresh
from atlas.consistency.trial import consistent, independent
from atlas.candidates import rewrite
from evals.atlas import reasons, paired, bounds
from itertools import product


class Atlas(unittest.TestCase):
    def test_disjoint(self):
        manifest()
        groups = [list(dataset(split)) for split in ("dev", "held", "legacy")] + [
            list(map(fn, range(240))) for fn in (fresh, independent)
        ]
        ids = set()
        families = set()
        for i, group in enumerate(groups):
            if i == 2:
                continue
            names = {key["family"] for _, key in group}
            self.assertFalse(families & names)
            families.update(names)
            for doc, key in group:
                self.assertNotIn(str(doc), ids)
                ids.add(str(doc))
                self.assertNotIn("decision", doc)
                self.assertNotIn("family", doc)

    def test_truth_tables(self):
        doc, _ = next(dataset("dev"))
        for v in product([None, 0, 200], repeat=3):
            for family in ("mandatory", "fallback", "threshold"):
                self.assertEqual(oracle(doc, v, family), decision(doc, v, family))

    def test_scope(self):
        for text in [
            "Under 4",
            "2 was logged under 7",
            "under 12",
            "12 or 13",
            "not 7",
        ]:
            self.assertEqual(scope(text), text)
        self.assertEqual(scope("9 was filed under rent"), "9 was filed for rent")
        self.assertIn("unknown", rewrite("draft 9", ["context"]))
        doc, _ = next(dataset("dev"))
        self.assertEqual(len(consistent(doc, {}, None)["values"]), 3)

    def test_rejections(self):
        b = dict(
            exact_count=3,
            accuracy=0.7,
            false_approvals=0,
            coverage=0.5,
            wrong_assertions=1,
            missed_fields=4,
        )
        for name, v in [
            ("false_approvals", 1),
            ("coverage", 0.47),
            ("accuracy", 0.6),
            ("wrong_assertions", 2),
        ]:
            self.assertTrue(reasons(b, {**b, "exact_count": 4, name: v}))
        self.assertEqual(propose(b, {"focus"}), "context")
        self.assertTrue(bounds(0, 100)[1] > 0)
        with self.assertRaises(ValueError):
            paired([{"id": 1}], [{"id": 2}])

    def test_corrupt_trace_fails_closed(self):
        import gzip
        import json
        from atlas.replay.report import collect, HERE

        ledger = json.loads(gzip.decompress((HERE / "frozen/ledger.json.gz").read_bytes()))
        ledger["dev-baseline"][0]["id"] = "wrong"
        with self.assertRaises(ValueError):
            collect(ledger)

    def test_order_invariance_on_additional_development_cases(self):
        from atlas.worlds import generate
        for i in range(1000, 1120):
            doc, _ = generate(i)
            reversed_doc = {**doc, "primary": "\n".join(reversed(doc["primary"].splitlines()))}
            self.assertEqual(consistent(doc, {}, None)["values"], consistent(reversed_doc, {}, None)["values"])

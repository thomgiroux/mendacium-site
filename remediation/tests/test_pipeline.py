from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from provenance_agent.sources import CONGRESS, GOVINFO_POLICY, MULTILINGUAL, digest
from remediation.ingest import stage
from remediation.pipeline import Overlap, collision_counts, cross_corpus_screen, isolate, reconcile, verify_inputs


def row(record_id, text, split, source, labels=("loaded_language",)):
    return {"id": record_id, "text_sha256": digest(text.encode()), "split": split,
            "path": split + ".jsonl", "line": 1, "source_group": source, "labels": labels, "flags": set()}


class RemediationTests(unittest.TestCase):
    def test_deduplication_and_holdout_preserve_test(self):
        train = row("train", "same text", "train", "package")
        test = row("test", "same text", "test", "package")
        neighbor = row("neighbor", "different text", "train", "package")
        self.assertEqual(collision_counts([train, test, neighbor])["cross_split_normalized_groups"], 1)
        self.assertEqual(isolate([train, test, neighbor]), [test])
        self.assertIn("duplicate_removed", train["flags"])
        self.assertIn("train_source_group_reserved_for_test", neighbor["flags"])

    def test_conflicting_labels_quarantine_both_versions(self):
        one = row("old", "same text", "train", "first")
        two = row("new", "same text", "test", "second", ("none",))
        self.assertEqual(isolate([one, two]), [])
        self.assertTrue(all("conflicting_duplicate_text" in record["flags"] for record in (one, two)))

    def test_cross_corpus_leakage_is_counted(self):
        test = row("a", "same", "test", "CREC-2025-01-10-pt1-PgS200")
        train = row("b", "same", "train", ("source", "govinfo:CREC-2025-01-10"))
        other = row("c", "different", "train", ("source", "govinfo:CREC-2025-01-10"))
        counts = cross_corpus_screen({CONGRESS: [test], MULTILINGUAL: [train, other]})
        self.assertEqual(counts["shared_normalized_groups_before"], 1)
        self.assertTrue(test["flags"])
        self.assertIn("cross_corpus_test_package_reserved", other["flags"])

    def test_confirmed_overlap_distinguished_from_short_shared_language(self):
        benchmark = " ".join(f"word{i}" for i in range(130))
        index = Overlap([{"excerpt": benchmark, "source_id": "public"}])
        self.assertEqual(index.check("public", "anything"), "confirmed_public_benchmark_source_id")
        self.assertEqual(index.check("other", " ".join(benchmark.split()[:16]) + " different ending"),
                         "suspected_public_benchmark_span_overlap")
        partial = "prefix words " + " ".join(benchmark.split()[30:100]) + " suffix words"
        self.assertEqual(index.check("other", partial), "confirmed_public_benchmark_extended_span")

    def test_metadata_only_backfilled_for_exact_payload(self):
        source = {"chunk_id": "a", "text": "pinned text", "confidence": 0.5, "label": "none"}
        different = {**source, "chunk_id": "b", "confidence": 0.6}
        parquet = [({**source, "annotator_model": "exact-model"}, "train.parquet", 1, "p1"),
                   ({**different, "confidence": 0.9, "annotator_model": "other-model"}, "train.parquet", 2, "p2")]
        jsonl = [(source, "train.jsonl", 1, "j1"), (different, "train.jsonl", 2, "j2")]
        from io import StringIO
        receipts = StringIO()
        with patch("remediation.pipeline.readings", side_effect=[iter(parquet), iter(jsonl)]):
            result = reconcile([], [], receipts)
        self.assertEqual(result["annotation_model_verified_from_parquet"], 1)
        self.assertEqual(result["unequal_payload"], 1)
        self.assertIn('"canonical_parquet_row_sha256":"p1"', receipts.getvalue())
        self.assertNotIn("other-model", receipts.getvalue())

    def test_pin_mismatch_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "differ"):
            verify_inputs([{"path": "test", "sha256": "expected"}], [(Path("test"), {"path": "test", "sha256": "wrong"})])

    def test_intake_requires_original_rights_attestation_and_pins(self):
        sentence = "This is a synthetic fixture with enough separate words to test official transcription and specifically scoped approval with exact bytes."
        raw = ("<pre>" + sentence + "</pre>").encode()
        policy = b"fixture policy"
        client = type("Client", (), {"fetch": lambda self, url: policy if url == GOVINFO_POLICY else raw})()
        approval = {
            "approval_id": "fixture-only", "reviewer": "Synthetic tester", "attribution": "Synthetic attribution",
            "rights_rationale": "Synthetic official authorship attestation for a unit test only.", "approved_on": "2026-01-01",
            "origin": "original_official_federal_work", "source_license": "US-public-domain",
            "contains_third_party_material": False, "rights_evidence_url": GOVINFO_POLICY,
            "rights_evidence_sha256": digest(policy), "source_sha256": digest(raw),
            "granule_id": "CREC-2025-01-10-pt1-PgS200", "text": sentence,
        }
        self.assertEqual(stage(approval, client)["annotation_status"], "unannotated")
        with self.assertRaises(ValueError):
            stage({**approval, "contains_third_party_material": True}, client)
        with self.assertRaises(ValueError):
            stage({**approval, "text": sentence.lower()}, client)
        with self.assertRaises(ValueError):
            stage({**approval, "source_sha256": "bad"}, client)

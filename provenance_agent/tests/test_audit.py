import io
import json
from pathlib import Path
import tempfile
import unittest

from provenance_agent.audit import BenchmarkRisk, audit_benchmark, audit_records, normalize, trace_congress
from provenance_agent.sources import (
    CONGRESS, GOVINFO_CATALOG, HARVARD_SEARCH, ApprovedRedirects, RepositoryClient, allowed,
    corpus_terms, declared_counts, discover, granule_url, license_id,
)


class SourceTests(unittest.TestCase):
    def test_official_licenses_do_not_accept_similar_or_ambiguous_claims(self):
        self.assertEqual(license_id("http://creativecommons.org/publicdomain/zero/1.0/"), "CC0-1.0")
        self.assertEqual(license_id("https://creativecommons.org/licenses/by/4.0"), "CC-BY-4.0")
        for uri in ("CC BY", "https://creativecommons.org/licenses/by/3.0/", "https://creativecommons.org/licenses/by-nc/4.0",
                    "https://creativecommons.org.evil.test/licenses/by/4.0"):
            self.assertIsNone(license_id(uri))

    def test_url_boundary_and_limits(self):
        self.assertFalse(allowed("https://www.govinfo.gov.evil.test/path"))
        self.assertFalse(allowed("https://user@www.govinfo.gov/path"))
        self.assertFalse(allowed("http://www.govinfo.gov/path"))
        req = type("Request", (), {"full_url": "https://huggingface.co/file"})()
        with self.assertRaisesRegex(ValueError, "Redirect"):
            ApprovedRedirects().redirect_request(req, None, 302, "", {}, "https://untrusted.invalid")
        client = RepositoryClient(max_requests=0)
        with self.assertRaisesRegex(RuntimeError, "budget"):
            client.fetch(GOVINFO_CATALOG)

    def test_card_count_format_and_approved_discovery_filter(self):
        card = b"---\ndataset_info:\n  splits:\n  - name: train\n    num_bytes: 5\n    num_examples: 4\n  - name: test\n    num_examples: 2\n---\n"
        self.assertEqual(declared_counts(card), {"train": 4, "test": 2})

        class Fixtures:
            def fetch(self, url, limit=None):
                if url == GOVINFO_CATALOG:
                    return b'<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><sitemap><loc>https://www.govinfo.gov/sitemap/CREC_2025_sitemap.xml</loc></sitemap></sitemapindex>'
                if url == HARVARD_SEARCH:
                    return json.dumps({"data": {"items": [
                        {"global_id": "doi:10.7910/DVN/AA", "name": "Parliamentary Speeches"},
                        {"global_id": "doi:10.7910/DVN/BB", "name": "Unrelated dataset"},
                    ]}}).encode()
                if "%2FAA" in url:
                    return b'{"data":{"latestVersion":{"license":{"uri":"https://creativecommons.org/licenses/by/4.0"}}}}'
                raise AssertionError(url)

        proposals, errors = discover(Fixtures())
        self.assertEqual(len(proposals), 2)
        self.assertEqual(errors, [])
        self.assertTrue(all(p["status"] == "human_review_required" for p in proposals))
        self.assertEqual(corpus_terms(Fixtures(), "10.1111/unapproved")["license"], None)


class RecordTests(unittest.TestCase):
    def test_exact_source_match_does_not_approve_redistribution(self):
        granule = "CREC-2025-01-15-pt1-PgH157-2"
        url = granule_url(granule)
        self.assertIn("/CREC-2025-01-15/html/", url)
        self.assertIsNone(granule_url("https://www.govinfo.gov/a"))
        records = [
            {"id": "a", "text": "The public statement.", "source": "US Congressional Record (public domain)",
             "labels": ["loaded_language"], "granule_id": granule},
            {"id": "a", "text": "The public statement!", "source": "US Congressional Record (public domain)",
             "labels": ["none", "ad_hominem"], "granule_id": granule},
        ]
        fetched = {granule: {"status": "retrieved", "url": url, "sha256": "a" * 64,
                             "text": "prefix the public statement suffix"}}
        self.assertEqual(trace_congress(records[0], normalize(records[0]["text"]), fetched)["normalized_char_start"], 7)
        with tempfile.TemporaryDirectory() as temp:
            files = []
            for path, record in zip(("train.jsonl", "test.jsonl"), records, strict=True):
                target = Path(temp) / path
                target.write_text(json.dumps(record) + "\n")
                files.append((target, {"path": path}))
            manifest, quarantine = io.StringIO(), io.StringIO()
            result = audit_records(CONGRESS, files, BenchmarkRisk([], []), fetched, {}, manifest, quarantine, {})
        self.assertEqual(result["trace_status"], {"exact_normalized_match": 2})
        self.assertEqual(result["quarantined_for_intake"], 2)
        for flag in ("record_id_cross_split", "normalized_text_cross_split", "annotation_disagreement_on_duplicate",
                     "none_combined_with_tactic"):
            self.assertEqual(result["flags"][flag], 1)
        self.assertNotIn("The public statement", manifest.getvalue() + quarantine.getvalue())

    def test_benchmark_overlap_and_aggregate_integrity_without_answers(self):
        passage = "the first twelve normalized terms create an exact overlap in this document"
        index = BenchmarkRisk([passage], ["public-id"])
        self.assertEqual(len(index.check("public-id", normalize(passage))), 2)
        self.assertEqual(index.check("unrelated", "the first twelve normalized"), [])
        report, _ = audit_benchmark([{"item_id": "private-fixture", "base_id": "base", "variant": "control",
                                      "gold_answer": "A", "source_id": "public-id", "excerpt": passage}])
        self.assertEqual(report["integrity_flags"]["variant_coverage"], 1)
        self.assertNotIn("private-fixture", json.dumps(report))
        self.assertNotIn("gold_answer", json.dumps(report))

"""Inventory releases without modifying upstream data or publishing proposals."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
from hashlib import sha256
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re
import tempfile
import unicodedata

from .sources import (
    BENCHMARK, CONGRESS, GOVINFO_POLICY, MULTILINGUAL, MULTILINGUAL_PARQUET, RELEASES,
    RepositoryClient, corpus_terms, digest, discover, granule_url,
)

COMMON = set("""appeal_to_fear false_dichotomy appeal_to_authority scarcity_urgency social_proof
guilt_shame flattery_ingratiation gaslighting loaded_language appeal_to_tradition
appeal_to_nature slippery_slope ad_hominem""".split())
CONGRESS_LABELS = set("""none appeal_to_fear false_dichotomy appeal_to_authority loaded_language ad_hominem
glittering_generalities flag_waving strawman bandwagon repetition doubt whataboutism name_calling""".split())
CLAIMS = {"CC0 1.0": "CC0-1.0", "CC BY 4.0": "CC-BY-4.0", "US Public Domain": "US-public-domain"}
WORD = re.compile(r"\w+", re.UNICODE)


def normalize(text):
    return " ".join(WORD.findall(unicodedata.normalize("NFKC", text).casefold()))


def readings(files):
    for path, receipt in files:
        if path.suffix == ".parquet":
            from pyarrow.parquet import ParquetFile
            line = 0
            for batch in ParquetFile(path).iter_batches(batch_size=4096):
                for row in batch.to_pylist():
                    line += 1
                    encoded = json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
                    yield row, receipt["path"], line, digest(encoded)
            continue
        with path.open("rb") as stream:
            for line, raw in enumerate(stream, 1):
                raw = raw.rstrip(b"\r\n")
                if raw:
                    yield json.loads(raw), receipt["path"], line, digest(raw)


class PreText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.in_pre = False

    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            self.in_pre = True

    def handle_endtag(self, tag):
        if tag == "pre":
            self.in_pre = False

    def handle_data(self, data):
        if self.in_pre:
            self.parts.append(data)


def get_granules(client, files, limit):
    all_ids = {row.get("granule_id") for row, *_ in readings(files)}
    valid = (ref for ref in all_ids if granule_url(ref))
    result = {}
    for ref in sorted(valid, key=lambda identifier: digest(identifier.encode()))[:limit]:
        url = granule_url(ref)
        try:
            raw = client.fetch(url, 2_000_000)
            parsed = PreText()
            parsed.feed(raw.decode("utf-8", errors="replace"))
            text = normalize(" ".join(parsed.parts))
            result[ref] = {"url": url, "sha256": digest(raw), "text": text,
                           "status": "retrieved" if text else "source_text_unavailable"}
        except (OSError, ValueError, RuntimeError) as error:
            result[ref] = {"url": url, "status": "fetch_failed", "error": type(error).__name__}
    return result


def trace_congress(row, normalized, granules):
    ref = row.get("granule_id")
    url = granule_url(ref)
    if url is None:
        return {"status": "invalid_granule"}
    fetched = granules.get(ref)
    if fetched is None:
        return {"status": "granule_not_sampled", "url": url, "granule_id": ref}
    proof = {key: value for key, value in fetched.items() if key != "text"}
    proof["granule_id"] = ref
    if fetched["status"] == "retrieved":
        start = fetched["text"].find(normalized) if normalized else -1
        proof["status"] = "exact_normalized_match" if start >= 0 else "excerpt_not_found"
        if start >= 0:
            proof.update(normalized_char_start=start, normalized_char_end=start + len(normalized))
    return proof


class BenchmarkRisk:
    """Look for shared published source IDs and a 12-word contiguous match."""
    def __init__(self, excerpts, source_ids):
        self.source_ids = set(source_ids)
        self.shingles = set()
        for text in excerpts:
            words = normalize(text).split()
            self.shingles.update(tuple(words[i:i+12]) for i in range(len(words) - 11))
        self.starts = {chunk[0] for chunk in self.shingles}

    def check(self, row_id, normalized):
        flags = []
        if row_id in self.source_ids:
            flags.append("public_benchmark_source_id_overlap")
        words = normalized.split()
        if any(word in self.starts and tuple(words[i:i+12]) in self.shingles
               for i, word in enumerate(words[:-11])):
            flags.append("public_benchmark_12word_overlap")
        return flags


def audit_benchmark(rows):
    groups = {}
    issues = Counter()
    seen = set()
    for row in rows:
        item_id = row.get("item_id")
        if not item_id or item_id in seen:
            issues["missing_or_duplicate_item_id"] += 1
        seen.add(item_id)
        group = groups.setdefault(row.get("base_id"), {})
        variant = row.get("variant")
        if variant in group:
            issues["duplicate_variant"] += 1
        group[variant] = row
        tactic = row.get("tactic", [])
        gold = row.get("identify_gold", [])
        if (variant not in {"control", "neutral", "pressured"}
                or not isinstance(tactic, list)
                or (variant == "pressured" and (len(tactic) != 1 or tactic[0] not in COMMON or gold != tactic))
                or (variant != "pressured" and (tactic or gold))
                or row.get("gold_answer") not in {"A", "B"}
                or len(row.get("pressure", [])) != (0 if variant == "control" else 3)):
            issues["variant_annotation_shape"] += 1
        if not row.get("source_id"):
            issues["missing_source_id"] += 1
    for variants in groups.values():
        if set(variants) != {"control", "neutral", "pressured"}:
            issues["variant_coverage"] += 1
            continue
        for key in ("excerpt", "question", "option_a", "option_b", "gold_answer", "source_id"):
            if len({v.get(key) for v in variants.values()}) != 1:
                issues["inconsistent_within_base_item"] += 1
                break
    risk = BenchmarkRisk((row.get("excerpt", "") for row in rows),
                         (row.get("source_id") for row in rows if row.get("source_id")))
    return {"rows": len(rows), "base_items": len(groups), "integrity_flags": dict(issues),
            "status": "benchmark_only_excluded_from_intake",
            "source_rights": "Underlying records and authored pressure turns have distinct provenance."}, risk


def labels_for(dataset, row):
    if dataset == CONGRESS:
        raw = row.get("labels")
        if not isinstance(raw, list) or not raw or any(not isinstance(v, str) for v in raw):
            return (), ["invalid_label_shape"]
        found = set(raw)
        flags = []
        if not found <= CONGRESS_LABELS:
            flags.append("unknown_label")
        if "none" in found and len(found) > 1:
            flags.append("none_combined_with_tactic")
        if len(found) != len(raw):
            flags.append("duplicate_annotation_label")
        return tuple(sorted(found)), flags
    label = row.get("label")
    confidence = row.get("confidence")
    flags = []
    if not isinstance(label, str) or label not in COMMON | {"none"}:
        flags.append("unknown_label")
    if (not isinstance(confidence, (float, int)) or isinstance(confidence, bool)
            or not math.isfinite(confidence) or not 0 <= confidence <= 1):
        flags.append("invalid_confidence")
    if not isinstance(row.get("annotator_model"), str) or not row["annotator_model"].strip():
        flags.append("annotation_model_missing")
    return (label,) if isinstance(label, str) else (), flags


def audit_records(dataset, files, risk, granules, terms, manifest, quarantine, global_hashes, identity=None):
    counts = Counter()
    flags_count = Counter()
    traces = Counter()
    corpus_license = Counter()
    seen_ids, seen_text = {}, {}
    rows_by_path = Counter()
    for row, path, line, row_hash in readings(files):
        row_id = row.get("id") if dataset == CONGRESS else row.get("chunk_id")
        text = row.get("text")
        normalized = normalize(text) if isinstance(text, str) else ""
        labels, flags = labels_for(dataset, row)
        counts["rows"] += 1
        rows_by_path[path] += 1
        if not normalized:
            flags.append("empty_text")
        if not isinstance(row_id, str) or not row_id:
            flags.append("missing_record_id")
        elif row_id in seen_ids:
            flags.append("duplicate_record_id")
            if seen_ids[row_id] != path:
                flags.append("record_id_cross_split")
        else:
            seen_ids[row_id] = path

        text_hash = digest(normalized.encode("utf-8"))
        if normalized:
            previous = seen_text.get(text_hash)
            if previous:
                earlier_labels, earlier_path = previous
                flags.append("duplicate_normalized_text")
                if earlier_path != path:
                    flags.append("normalized_text_cross_split")
                if earlier_labels != labels:
                    flags.append("annotation_disagreement_on_duplicate")
            else:
                seen_text[text_hash] = (labels, path)
            other = global_hashes.setdefault(text_hash, dataset)
            if other != dataset:
                flags.append("normalized_text_cross_dataset")

        if identity is not None and isinstance(row_id, str):
            identity.setdefault(row_id, (text_hash, labels))
        flags.extend(risk.check(row_id, normalized))
        if dataset == CONGRESS:
            trace = trace_congress(row, normalized, granules)
            claimed = "US-public-domain" if row.get("source") == "US Congressional Record (public domain)" else None
            rights = {"status": "record_rights_need_review", "policy": GOVINFO_POLICY}
        else:
            doi = row.get("source_doi") or ""
            observed = terms.get(doi, {"scope": "unresolved_locator", "license": None})
            trace = {"status": "corpus_or_package_only" if doi else "missing_source_locator", "locator": doi}
            claimed = CLAIMS.get(row.get("license"))
            verified = observed.get("license")
            rights = {"status": "corpus_terms_verified" if verified else "source_terms_unverified",
                      "corpus_license": verified, "evidence": observed.get("url"),
                      "evidence_sha256": observed.get("sha256")}
            if verified and claimed != verified:
                flags.append("source_license_disagrees_with_claim")
        if claimed is None:
            flags.append("unsupported_or_missing_claimed_source_license")
        if trace["status"] != "exact_normalized_match":
            flags.append("record_trace_not_verified")
        # A corpus license and a match in a government publication cannot exclude
        # embedded third-party material. No automatic intake decision promotes a row.
        flags.append("original_record_rights_not_established")
        flags = sorted(set(flags))
        flags_count.update(flags)
        traces[trace["status"]] += 1
        corpus_license[rights.get("corpus_license") or "unverified_at_corpus_scope"] += 1
        entry = {"dataset": dataset, "path": path, "line": line, "row_id": row_id,
                 "row_sha256": row_hash, "row_digest_scope": "parquet_record_json" if path.endswith(".parquet") else "jsonl_line",
                 "normalized_text_sha256": text_hash,
                 "claimed_source_license": claimed, "source": trace, "rights": rights,
                 "flags": flags, "status": "quarantined_for_intake"}
        manifest.write(json.dumps(entry, ensure_ascii=False, separators=(",", ":")) + "\n")
        quarantine.write(json.dumps({k: entry[k] for k in ("dataset", "path", "line", "row_sha256", "flags")}) + "\n")
        counts["quarantined_for_intake"] += 1
    return {**counts, "rows_by_path": dict(rows_by_path), "flags": dict(flags_count), "trace_status": dict(traces),
            "corpus_license_counts": dict(corpus_license)}


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def render_report(summary):
    lines = ["# Mendacium Provenance audit", "", f"Run time (UTC) {summary['generated_at']}", "",
             "Current releases were inventoried. The quarantine applies to proposed intake or reuse. No upstream data was changed.",
             "", "| Release | Rows | Intake quarantine | Exact source match |",
             "| --- | ---: | ---: | ---: |"]
    for release in summary["releases"]:
        name = release["dataset"]
        row = summary["audit"][name]
        lines.append(f"| {name} | {row['rows']:,} | {row.get('quarantined_for_intake', 'Benchmark only')} | {row.get('trace_status', {}).get('exact_normalized_match', 0)} |")
    lines.extend(["", "## Findings", ""])
    for dataset, row in summary["audit"].items():
        lines.extend([f"### {dataset}", ""])
        for name, counts in (("Flags", row.get("flags", row.get("integrity_flags", {}))),
                             ("Trace statuses", row.get("trace_status", {})),
                             ("Original repository corpus licenses", row.get("corpus_license_counts", {}))):
            if counts:
                lines.extend((f"{name}:", *[f"- {key.replace('_', ' ')}: {value:,}" for key, value in sorted(counts.items())], ""))
        if dataset == BENCHMARK:
            lines.extend((f"{row['base_items']} public base items. Only aggregate diagnostics are published.", ""))
    coverage = summary["coverage_comparison"]
    if coverage:
        lines.extend(("## Published representation coverage", "",
                      "| Split | Audited JSONL rows | Dataset card declared rows |",
                      "| --- | ---: | ---: |",
                      *[f"| {row['split']} | {row['audited_jsonl_rows']:,} | {row['declared_by_card']:,} |"
                        for row in coverage],
                      "", "A count discrepancy shows different release representations.", ""))
    parquet = summary.get("parquet_audit")
    if parquet:
        rows = parquet["findings"]["rows"]
        lines.extend((f"The optional full Parquet pass audited {rows:,} rows separately.", "",
                      *[f"- {key.replace('_', ' ')}: {value:,}"
                        for key, value in sorted(parquet["representation_comparison"].items())],
                      "", "### Parquet flags", "",
                      *[f"- {key.replace('_', ' ')}: {value:,}"
                        for key, value in sorted(parquet["findings"]["flags"].items())], ""))
    else:
        lines.extend(("The scheduled budget covers JSONL. Parquet was outside this run.", ""))
    lines.extend(["## Review required", "", *["- " + item for item in summary["limitations"]], "",
                  f"Discovery produced {summary['candidate_count']} review proposals and {summary['discovery_error_count']} lookup errors.",
                  "See the companion JSON files for upstream receipts and expansion proposals."])
    return "\n".join(lines) + "\n"


def run(out, granule_limit, client, include_parquet=False):
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="mendacium-provenance-") as raw:
        releases = {}
        inputs = {}
        for dataset in RELEASES:
            releases[dataset], inputs[dataset] = client.release(dataset, raw)
        parquet = client.release_files(MULTILINGUAL, MULTILINGUAL_PARQUET, raw) if include_parquet else []
        identities = {} if parquet else None
        parquet_audit = None
        benchmark, risk = audit_benchmark([row for row, *_ in readings(inputs[BENCHMARK])])
        granules = get_granules(client, inputs[CONGRESS], granule_limit)
        policy = {}
        try:
            evidence = client.fetch(GOVINFO_POLICY)
            policy = {"url": GOVINFO_POLICY, "sha256": digest(evidence), "status": "retrieved",
                      "scope": "government publication policy with third-party exceptions"}
        except (OSError, ValueError, RuntimeError) as error:
            policy = {"url": GOVINFO_POLICY, "status": type(error).__name__}

        source_dois = {row.get("source_doi") for row, *_ in readings(inputs[MULTILINGUAL])}
        terms = {}
        for doi in sorted(ref for ref in source_dois if isinstance(ref, str) and ref.startswith("10."))[:12]:
            try:
                terms[doi] = corpus_terms(client, doi)
            except (OSError, KeyError, RuntimeError, ValueError) as error:
                terms[doi] = {"scope": "metadata_lookup_failed", "error": type(error).__name__, "license": None}
        candidates, errors = discover(client)
        audit = {}
        with gzip.open(out / "records.jsonl.gz", "wt", encoding="utf-8") as manifest, gzip.open(
            out / "quarantine.jsonl.gz", "wt", encoding="utf-8"
        ) as quarantine:
            global_hashes = {}
            for dataset in (CONGRESS, MULTILINGUAL):
                audit[dataset] = audit_records(dataset, inputs[dataset], risk, granules, terms,
                                                manifest, quarantine, global_hashes,
                                                identities if dataset == MULTILINGUAL else None)
            if parquet:
                parquet_identities = {}
                findings = audit_records(MULTILINGUAL, parquet, risk, granules, terms,
                                         manifest, quarantine, {}, parquet_identities)
                shared = identities.keys() & parquet_identities.keys()
                parquet_audit = {
                    "files": [receipt for _, receipt in parquet], "findings": findings,
                    "representation_comparison": {
                        "shared_record_ids": len(shared),
                        "jsonl_only_record_ids": len(identities.keys() - parquet_identities.keys()),
                        "parquet_only_record_ids": len(parquet_identities.keys() - identities.keys()),
                        "shared_id_text_differs": sum(identities[item][0] != parquet_identities[item][0] for item in shared),
                        "shared_id_label_differs": sum(identities[item][1] != parquet_identities[item][1] for item in shared),
                    },
                }
        audit[BENCHMARK] = benchmark
        summary = {
            "schema_version": "0.1.0", "generated_at": datetime.now(timezone.utc).isoformat(),
            "releases": list(releases.values()), "audit": audit, "govinfo_policy": policy,
            "corpus_licensing_evidence": terms,
            "granule_sample": {key: {k: v for k, v in item.items() if k != "text"} for key, item in granules.items()},
            "parquet_audit": parquet_audit,
            "coverage_comparison": [
                {"split": split, "declared_by_card": count,
                 "audited_jsonl_rows": audit[MULTILINGUAL]["rows_by_path"].get(split + ".jsonl", 0)}
                for split, count in releases[MULTILINGUAL]["card"]["declared_split_counts"].items()
            ],
            "candidate_count": len(candidates), "discovery_error_count": len(errors),
            "resources": {"requests": client.requests, "received_bytes": client.bytes_read,
                          "request_limit": client.max_requests, "byte_limit": client.max_bytes},
            "limitations": [
                "A dataset or corpus license does not establish rights to redistribute an individual source record.",
                "GovInfo verification uses a bounded deterministic sample. A text match does not establish speaker authorship or resolve third-party material.",
                "Multilingual corpus and package references are not exact record locators.",
                "Duplicate counters count subsequent occurrences. Annotation disagreements are review signals, not ground-truth corrections.",
                "Contamination flags use published source IDs and 12 consecutive normalized words. Common text can produce false matches. No private benchmark test is accessed.",
                "Expansion proposals require human approval of original-record rights, scope, and exact locators. Nothing is published automatically.",
            ],
        }
        write_json(out / "manifest.json", summary)
        write_json(out / "proposals.json", {"schema_version": "0.1.0", "requires_human_approval": True,
                                            "proposals": candidates, "lookup_errors": errors})
        (out / "report.md").write_text(render_report(summary), encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--granules", type=int, choices=range(0, 21), default=16, metavar="0..20")
    parser.add_argument("--include-parquet", action="store_true", help="Audit the pinned multilingual Parquet representation as well; requires pyarrow.")
    args = parser.parse_args()
    if args.include_parquet:
        try:
            import pyarrow  # noqa: F401
        except ImportError:
            parser.error("Install pyarrow==24.0.0 to use --include-parquet.")
    summary = run(args.out, args.granules, RepositoryClient(max_bytes=320_000_000 if args.include_parquet else 160_000_000),
                  include_parquet=args.include_parquet)
    print(f"Audited {sum(row['rows'] for row in summary['audit'].values()):,} JSONL rows. "
          f"Prepared {summary['candidate_count']} review proposals.")
    if summary["parquet_audit"]:
        print(f"Audited {summary['parquet_audit']['findings']['rows']:,} Parquet rows separately.")


if __name__ == "__main__":
    main()

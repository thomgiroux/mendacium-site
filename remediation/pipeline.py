"""Stage versioned remediation candidates; never upload or edit a hosted dataset."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from difflib import SequenceMatcher
import gzip
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from provenance_agent.audit import (
    BenchmarkRisk, get_granules, labels_for, normalize, readings, trace_congress, write_json,
)
from provenance_agent.sources import (
    BENCHMARK, CONGRESS, GOVINFO_POLICY, MULTILINGUAL, MULTILINGUAL_PARQUET, RELEASES, RepositoryClient, digest,
)

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "provenance/downloads/manifest.json"
VERSION = "0.1.0-rc.1"


def split(path):
    return "test" if path.rsplit("/", 1)[-1].startswith("test") else "train"


def identity(dataset, row):
    return row.get("id" if dataset == CONGRESS else "chunk_id")


def source_group(dataset, row):
    if dataset == CONGRESS:
        return row.get("granule_id")
    fields = [row.get(key) for key in ("source_name", "source_doi", "country", "body", "date")]
    return tuple(fields) if all(isinstance(value, str) and value.strip() for value in fields) else None


def reconcile(jsonl_files, parquet_files, receipts=None):
    """Only link a model ID when the entire legacy payload agrees with Parquet."""
    signatures = {}
    ambiguous = set()
    for row, path, _, row_sha in readings(parquet_files):
        key = (split(path), row.get("chunk_id"))
        if key in signatures:
            ambiguous.add(key)
        signatures[key] = (row, row_sha)
    counts = Counter()
    for row, path, line, legacy_sha in readings(jsonl_files):
        counts["jsonl_rows_before"] += 1
        key = (split(path), row.get("chunk_id"))
        candidate = signatures.get(key)
        if not candidate or key in ambiguous:
            counts["missing_or_ambiguous_counterpart"] += 1
            continue
        canonical, canonical_sha = candidate
        if not all(key in canonical and canonical[key] == value for key, value in row.items() if key != "annotator_model"):
            counts["unequal_payload"] += 1
            continue
        if not row.get("annotator_model"):
            if isinstance(canonical.get("annotator_model"), str) and canonical["annotator_model"].strip():
                counts["annotation_model_verified_from_parquet"] += 1
                if receipts is not None:
                    receipts.write(json.dumps({
                        "record_id": row["chunk_id"], "split": split(path), "jsonl_path": path,
                        "jsonl_line": line, "jsonl_row_sha256": legacy_sha,
                        "canonical_parquet_row_sha256": canonical_sha,
                        "annotator_model": canonical["annotator_model"], "status": "model_metadata_verified"
                    }, separators=(",", ":")) + "\n")
            else:
                counts["annotation_model_unresolved"] += 1
        elif row["annotator_model"] != canonical.get("annotator_model"):
            counts["annotation_model_conflict"] += 1
    counts["canonical_unique_split_ids"] = len(signatures)
    counts["ambiguous_canonical_split_ids"] = len(ambiguous)
    return dict(counts)


class Overlap:
    def __init__(self, benchmark_rows):
        self.excerpts = {normalize(row["excerpt"]) for row in benchmark_rows}
        self.excerpts = {text for text in self.excerpts if len(text.split()) >= 30}
        self.flags = BenchmarkRisk((row["excerpt"] for row in benchmark_rows),
                                   (row["source_id"] for row in benchmark_rows if row.get("source_id")))

    def check(self, row_id, normalized):
        flags = self.flags.check(row_id, normalized)
        if "public_benchmark_source_id_overlap" in flags:
            return "confirmed_public_benchmark_source_id"
        if flags:
            words = normalized.split()
            if len(words) >= 30 and any(normalized in text or text in normalized for text in self.excerpts):
                return "confirmed_public_benchmark_passage_containment"
            if len(words) >= 60:
                for excerpt in self.excerpts:
                    other = excerpt.split()
                    if len(other) < 60:
                        continue
                    longest = SequenceMatcher(None, words, other, autojunk=False).find_longest_match().size
                    if longest >= 60 and longest * 2 >= min(len(words), len(other)):
                        return "confirmed_public_benchmark_extended_span"
            return "suspected_public_benchmark_span_overlap"
        return None


def iter_entries(dataset, files, overlap, granules):
    for row, path, line, row_sha in readings(files):
        normalized = normalize(row["text"]) if isinstance(row.get("text"), str) else ""
        row_id = identity(dataset, row)
        labels, flags = labels_for(dataset, row)
        if not row_id or not normalized:
            flags.append("invalid_identity_or_text")
        key = source_group(dataset, row)
        if not key:
            flags.append("source_group_unresolved")
        overlap_flag = overlap.check(row_id, normalized)
        if overlap_flag:
            flags.append(overlap_flag)
        trace = (trace_congress(row, normalized, granules) if dataset == CONGRESS
                 else {"status": "original_record_locator_unresolved", "corpus_or_package": row.get("source_doi")})
        yield {
            "id": row_id, "split": split(path), "path": path, "line": line, "row_sha256": row_sha,
            "text_sha256": digest(normalized.encode()) if normalized else None,
            "source_group": key, "labels": labels, "flags": set(flags), "trace": trace,
        }


def collision_counts(entries):
    texts = defaultdict(set)
    groups = defaultdict(set)
    for entry in entries:
        if entry["text_sha256"]:
            texts[entry["text_sha256"]].add(entry["split"])
        if entry["source_group"]:
            groups[entry["source_group"]].add(entry["split"])
    return {
        "rows": len(entries), "normalized_duplicate_occurrences": sum(bool(r["text_sha256"]) for r in entries) - len(texts),
        "cross_split_normalized_groups": sum(len(splits) > 1 for splits in texts.values()),
        "cross_split_source_groups": sum(len(splits) > 1 for splits in groups.values()),
    }


def isolate(entries):
    by_id, by_text = defaultdict(list), defaultdict(list)
    for row in entries:
        if row["id"]:
            by_id[row["id"]].append(row)
        if row["text_sha256"]:
            by_text[row["text_sha256"]].append(row)
    # Conflicting versions of the same ID or text are never majority-voted.
    for kind, groups in (("id", by_id), ("text", by_text)):
        for group in groups.values():
            if len(group) < 2:
                continue
            if len({(row["text_sha256"], row["labels"]) for row in group}) > 1:
                for row in group:
                    row["flags"].add("conflicting_duplicate_" + kind)
    # Prefer a test row and stable pinned location. A duplicate with different
    # source attribution cannot be silently substituted.
    seen_ids, seen_text = set(), set()
    for row in sorted(entries, key=lambda row: (row["split"] != "test", row["path"], row["line"])):
        if row["id"] in seen_ids or row["text_sha256"] in seen_text:
            row["flags"].add("duplicate_removed")
        if row["id"]:
            seen_ids.add(row["id"])
        if row["text_sha256"]:
            seen_text.add(row["text_sha256"])
    # Reserve every known test source group, including a quarantined test item.
    test_groups = {r["source_group"] for r in entries if r["split"] == "test" and r["source_group"]}
    for row in entries:
        if row["split"] == "train" and row["source_group"] in test_groups:
            row["flags"].add("train_source_group_reserved_for_test")
    return [row for row in entries if not row["flags"]]


def receipt(row, version):
    return {
        "release_version": version, "record_id": row["id"], "split": row["split"],
        "path": row["path"], "line": row["line"], "row_sha256": row["row_sha256"],
        "text_sha256": row["text_sha256"],
        "trace": row["trace"], "flags": sorted(row["flags"]),
        "status": "excluded_from_candidate" if row["flags"] else "awaits_original_rights_review",
    }


def govinfo_package(entry):
    group = entry["source_group"]
    locator = group if isinstance(group, str) else group[1] if group else ""
    hit = re.match(r"(?:govinfo:)?(CREC-\d{4}-\d{2}-\d{2})(?:-|$)", locator)
    return hit[1] if hit else None


def cross_corpus_screen(sets):
    congress, multilingual = sets[CONGRESS], sets[MULTILINGUAL]
    common = ({row["text_sha256"] for row in congress} & {row["text_sha256"] for row in multilingual}) - {None}
    blocks = Counter()
    for rows, other in ((congress, multilingual), (multilingual, congress)):
        test_packages = {govinfo_package(row) for row in other if row["split"] == "test"} - {None}
        for row in rows:
            if row["text_sha256"] in common:
                row["flags"].add("cross_corpus_normalized_duplicate")
                blocks["normalized_rows_quarantined"] += 1
            if row["split"] == "train" and govinfo_package(row) in test_packages:
                row["flags"].add("cross_corpus_test_package_reserved")
                blocks["train_rows_in_other_corpus_test_package"] += 1
    return {"shared_normalized_groups_before": len(common), **blocks}


def audit_dataset(dataset, entries, out):
    before = collision_counts(entries)
    retained = isolate(entries)
    after = collision_counts(retained)
    if any(after[key] for key in ("normalized_duplicate_occurrences", "cross_split_normalized_groups",
                                  "cross_split_source_groups")):
        raise RuntimeError("Structural remediation invariant failed.")
    name = dataset.rsplit("/", 1)[-1]
    with gzip.open(out / (name + ".decisions.jsonl.gz"), "wt", encoding="utf-8") as stream:
        for row in entries:
            stream.write(json.dumps(receipt(row, VERSION), separators=(",", ":")) + "\n")
    prioritized = sorted(retained, key=lambda row: row["trace"]["status"] != "exact_normalized_match")
    sample = [receipt(row, VERSION) for row in prioritized[:10]]
    checks = Counter(flag for row in entries for flag in row["flags"])
    traces = Counter(row["trace"]["status"] for row in entries)
    retained_traces = Counter(row["trace"]["status"] for row in retained)
    return {"before": before, "after_structural_screen": after, "flag_counts": dict(checks),
            "trace_status": dict(traces), "retained_trace_status": dict(retained_traces),
            "review_candidate_splits": dict(Counter(row["split"] for row in retained)),
            "training_eligible": 0, "redistribution_approved": 0, "review_candidate_receipts": sample}


def verify_inputs(baseline, files):
    expected = {receipt["path"]: receipt["sha256"] for receipt in baseline}
    current = {receipt["path"]: receipt["sha256"] for _, receipt in files}
    if current != expected:
        raise ValueError("Release bytes differ from the reviewed Provenance snapshot.")


def execute(out, client):
    out.mkdir(parents=True, exist_ok=False)
    audit = json.loads(BASELINE.read_text())
    baselines = {release["dataset"]: release for release in audit["releases"]}
    results = {}
    with TemporaryDirectory(prefix="mendacium-remediation-") as raw:
        inputs = {}
        for dataset in RELEASES:
            _, inputs[dataset] = client.release(dataset, raw)
            verify_inputs(baselines[dataset]["files"], inputs[dataset])
        parquet = client.release_files(MULTILINGUAL, MULTILINGUAL_PARQUET, raw)
        verify_inputs(audit["parquet_audit"]["files"], parquet)
        with gzip.open(out / "annotation-reconciliation.jsonl.gz", "wt", encoding="utf-8") as receipts:
            reconciliation = reconcile(inputs[MULTILINGUAL], parquet, receipts)
        granules = get_granules(client, inputs[CONGRESS], 40)
        policy = client.fetch(GOVINFO_POLICY)
        overlap = Overlap([row for row, *_ in readings(inputs[BENCHMARK])])
        entries = {dataset: list(iter_entries(dataset, files, overlap, granules))
                   for dataset, files in ((CONGRESS, inputs[CONGRESS]), (MULTILINGUAL, parquet))}
        cross_corpus = cross_corpus_screen(entries)
        for dataset, records in entries.items():
            results[dataset] = audit_dataset(dataset, records, out)
        retained_hashes = [{row["text_sha256"] for row in records if not row["flags"]}
                           for records in entries.values()]
        cross_corpus["shared_normalized_groups_after"] = len(set.intersection(*retained_hashes))
        if cross_corpus["shared_normalized_groups_after"]:
            raise RuntimeError("Cross-corpus duplicate survived the structural screen.")
    result = {
        "schema_version": 1, "release_candidate_version": VERSION, "created_at": datetime.now(timezone.utc).isoformat(),
        "input_audit_sha256": digest(BASELINE.read_bytes()), "benchmark_revision": baselines[BENCHMARK]["revision"],
        "govinfo_policy": {"url": GOVINFO_POLICY, "sha256": digest(policy)},
        "govinfo_granules_sampled": len(granules),
        "resources": {"requests": client.requests, "received_bytes": client.bytes_read},
        "reconciliation": reconciliation, "datasets": results, "cross_corpus_screen": cross_corpus,
        "publication": {"state": "blocked_pending_original_rights", "requires_human_approval": True,
                        "upstream_changes": 0, "publishable_rows": 0},
        "runtime": {"learned_training_enabled": False, "evidence_index_rows": 0},
    }
    write_json(out / "release-candidate.json", result)
    # No excerpt export until exact source rights are verified through intake.
    from .ingest import export_records
    export_records(out, [])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = execute(args.out, RepositoryClient(max_bytes=320_000_000))
    print(json.dumps({"version": VERSION, "publication": result["publication"],
                      "candidate_counts": {d: r["after_structural_screen"]["rows"] for d, r in result["datasets"].items()}}, indent=2))


if __name__ == "__main__":
    main()

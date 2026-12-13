"""Read-only approved intake for exact official GovInfo excerpts."""
import argparse
from datetime import date
import gzip
import json
from pathlib import Path
import re
from zipfile import ZipFile

from provenance_agent.audit import PreText, normalize, write_json
from provenance_agent.sources import GOVINFO_POLICY, RepositoryClient, digest, granule_url
from .pipeline import CONGRESS, MULTILINGUAL, ROOT, Overlap, VERSION

PUBLIC_PILOT_SHA256 = "8dc70caff49200dd9c67cb9688d97958fd9e415e60c0bedc141c78f281e8e995"

FIELDS = [
    "record_id", "text", "source_url", "source_sha256", "granule_id", "source_license",
    "rights_evidence_url", "rights_evidence_sha256", "approval_id", "reviewer",
    "approved_on", "attribution", "annotation_status",
]


def export_records(out, records):
    from pyarrow import Table, schema, string
    from pyarrow.parquet import write_table
    layout = schema([(key, string()) for key in FIELDS])
    with (out / "approved-records.jsonl").open("w", encoding="utf-8") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    write_table(Table.from_pylist(records, schema=layout), out / "approved-records.parquet")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def stage(approval, client):
    """Check a human rights decision against exact archived bytes and text."""
    for key in ("approval_id", "reviewer", "attribution", "rights_rationale"):
        value = approval.get(key)
        require(isinstance(value, str) and len(value.strip()) >= 3, "Missing human approval evidence.")
    approved_on = date.fromisoformat(approval["approved_on"])
    require(approved_on <= date.today(), "Approval date is in the future.")
    require(approval.get("origin") == "original_official_federal_work"
            and approval.get("contains_third_party_material") is False
            and approval.get("source_license") == "US-public-domain",
            "Approval must document original federal authorship and exclude third-party material.")
    require(approval.get("rights_evidence_url") == GOVINFO_POLICY, "Unapproved rights evidence URL.")
    url = granule_url(approval.get("granule_id"))
    require(url is not None, "Invalid official granule ID.")
    quote = approval.get("text")
    require(isinstance(quote, str) and 20 <= len(normalize(quote).split()) and len(quote) <= 12_000,
            "Provide a bounded exact quotation with sufficient context.")
    rights = client.fetch(GOVINFO_POLICY)
    require(digest(rights) == approval.get("rights_evidence_sha256"), "Rights-policy bytes differ from the approved receipt.")
    raw = client.fetch(url)
    require(digest(raw) == approval.get("source_sha256"), "Official bytes differ from the approved receipt.")
    parser = PreText()
    parser.feed(raw.decode("utf-8", errors="replace"))
    canonical = lambda value: re.sub(r"\s+", " ", value).strip()
    official = canonical("".join(parser.parts))
    require(canonical(quote) in official, "Quotation does not match the approved official source.")
    return {
        "record_id": "govinfo-" + digest((approval["granule_id"] + "\0" + normalize(quote)).encode())[:32],
        "text": quote, "source_url": url, "source_sha256": digest(raw), "granule_id": approval["granule_id"],
        "source_license": approval["source_license"], "rights_evidence_url": GOVINFO_POLICY,
        "rights_evidence_sha256": digest(rights), "approval_id": approval["approval_id"], "reviewer": approval["reviewer"],
        "approved_on": approved_on.isoformat(), "attribution": approval["attribution"], "annotation_status": "unannotated",
    }


def safeguards(inventory):
    with ZipFile(ROOT / "downloads/psyop-bench.zip") as archive:
        raw = archive.read("track_a_items.jsonl")
    require(digest(raw) == PUBLIC_PILOT_SHA256, "Public benchmark fixture differs from the pinned bytes.")
    overlap = Overlap([json.loads(line) for line in raw.splitlines()])
    manifest = json.loads((inventory / "release-candidate.json").read_text())
    require(manifest["release_candidate_version"] == VERSION, "Intake inventory has an incompatible version.")
    hashes, reserved = set(), set()
    for dataset in (CONGRESS, MULTILINGUAL):
        name = dataset.rsplit("/", 1)[-1]
        with gzip.open(inventory / (name + ".decisions.jsonl.gz"), "rt") as stream:
            for line in stream:
                entry = json.loads(line)
                if entry["text_sha256"]:
                    hashes.add(entry["text_sha256"])
                if entry["split"] == "test":
                    source = entry["trace"]
                    granule = source.get("granule_id") or source.get("corpus_or_package")
                    if isinstance(granule, str) and "CREC-" in granule:
                        reserved.add(granule[granule.index("CREC-"):][:15])
    return overlap, hashes, reserved


def run(approvals, out, client, inventory):
    require(isinstance(approvals, list) and len(approvals) <= 20, "Supply at most 20 individual approvals.")
    overlap, existing, reserved = safeguards(inventory)
    out.mkdir(parents=True, exist_ok=False)
    accepted, quarantine = [], []
    seen = set()
    for number, approval in enumerate(approvals, 1):
        try:
            require(isinstance(approval, dict), "Approval must be an object.")
            record = stage(approval, client)
            normalized = normalize(record["text"])
            key = digest(normalized.encode())
            require(not overlap.check(record["record_id"], normalized), "Public benchmark overlap requires review.")
            require(record["granule_id"][:15] not in reserved, "Source package reserved for test isolation.")
            require(key not in seen and key not in existing, "Duplicate approved quotation.")
        except (ValueError, KeyError, TypeError, OSError, RuntimeError) as error:
            # Do not include proposed quotations or remotely supplied error details.
            quarantine.append({"approval_number": number, "status": "quarantined", "reason": type(error).__name__})
            continue
        seen.add(key)
        accepted.append(record)
    export_records(out, accepted)
    write_json(out / "intake.json", {"staged": len(accepted), "quarantine": quarantine,
                                     "publication_approval_required": True, "upstream_changes": 0,
                                     "eligible_for_training": 0})
    return len(accepted)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approvals", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, required=True, help="Completed remediation output with full decision receipts.")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.approvals.stat().st_size > 300_000:
        parser.error("Approval file is larger than 300 KB.")
    approvals = json.loads(args.approvals.read_text())
    print(f"Staged {run(approvals, args.out, RepositoryClient(max_requests=40, max_bytes=30_000_000), args.inventory)} reviewed records locally.")


if __name__ == "__main__":
    main()

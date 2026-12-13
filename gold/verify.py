"""Verify Gold packets against private source snapshots and the public receipt."""
import argparse
from collections import Counter
from html import unescape
import json
import re
from pathlib import Path

from gold.build import QUOTAS, YEARS, digest


def verify(directory, receipt_file):
    receipt = json.loads(receipt_file.read_text())
    normalized = set()
    documents = {}
    total = 0
    cache = directory / "snapshots"
    for evidence in receipt["rights_evidence"]:
        raw = (cache / digest(evidence["url"].encode())).read_bytes()
        if digest(raw) != evidence["sha256"]:
            raise ValueError("rights evidence changed")
    for split in QUOTAS:
        raw = (directory / f"{split}.json").read_bytes()
        expected = receipt["counts"][split]
        if digest(raw) != expected["sha256"]:
            raise ValueError(f"{split} packet digest mismatch")
        rows = json.loads(raw)
        ids = set()
        for row in rows:
            source = row["source"]
            number, date = source["document_number"], source["publication_date"]
            url = f"https://www.govinfo.gov/content/pkg/FR-{date}/html/{number}.htm"
            if (source["url"] != url or YEARS[int(date[:4])] != split or row["split"] != split
                    or documents.setdefault(number, split) != split
                    or source["rights"]["evidence"] != receipt["rights_evidence"]):
                raise ValueError("source or split mismatch")
            original = (cache / digest(url.encode())).read_bytes()
            start, end = source["start_byte"], source["end_byte"]
            excerpt = " ".join(unescape(original[start:end].decode()).split())
            text_sha = digest(excerpt.encode())
            if (digest(original) != source["sha256"] or not 0 <= start < end <= len(original)
                    or excerpt != row["text"] or text_sha != row["text_sha256"]
                    or row["id"] != digest(f"{number}:{start}:{text_sha}".encode())
                    or row["id"] in ids):
                raise ValueError("excerpt or source fingerprint mismatch")
            ids.add(row["id"])
            key = tuple(re.findall(r"[a-z0-9]+", excerpt.lower()))
            if key in normalized:
                raise ValueError("exact duplicate")
            normalized.add(key)
        if (Counter(row["stratum"] for row in rows) != expected["strata"]
                or len({row["source"]["document_number"] for row in rows}) != expected["documents"]):
            raise ValueError("stratum or document counts do not match")
        total += len(rows)
    if total != receipt["candidate_records"]:
        raise ValueError("candidate count mismatch")
    return total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--receipt", type=Path, default=Path(__file__).with_name("candidate-report.json"))
    args = parser.parse_args()
    print(f"Verified {verify(args.directory, args.receipt)} locally staged records.")

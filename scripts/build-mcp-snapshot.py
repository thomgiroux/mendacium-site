"""Build or check the reviewed public MCP evidence snapshot from fixed Hub revisions."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
HUB = "https://huggingface.co/datasets/"
PINS = {
    "LeTG/congress-psyop-dataset": "261238e47f1c45f83088fd1ae5e4a9150bd27a94",
    "LeTG/multilingual-psyop-100k": "9d6127f57744e615f62328fdabe8968eebdc6706",
    "LeTG/psyop-bench": "ce7c70280e358f95675768741c6517411227c185",
}
BENCH = "LeTG/psyop-bench"
DATASET_LICENSES = {
    "LeTG/congress-psyop-dataset": "cc0-1.0",
    "LeTG/multilingual-psyop-100k": "cc-by-4.0",
    BENCH: "cc-by-4.0",
}
APPROVED_LICENSES = {"CC0 1.0", "CC BY 4.0", "US Public Domain", "US public domain"}


def fetch(dataset, path):
    with urlopen(f"{HUB}{dataset}/resolve/{PINS[dataset]}/{path}", timeout=60) as response:
        return response.read()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def normalized(text):
    return " ".join(text.casefold().split())


def build():
    for dataset, revision in PINS.items():
        url = f"https://huggingface.co/api/datasets/{dataset}/revision/{revision}"
        with urlopen(url, timeout=20) as response:
            info = json.load(response)
        if (info["id"] != dataset or info["sha"] != revision or info.get("private") or info.get("gated")
                or info.get("cardData", {}).get("license") != DATASET_LICENSES[dataset]):
            raise ValueError(f"Unexpected Hub provenance: {dataset}")
    candidates = json.loads((ROOT / "sentinel/evidence.json").read_text(encoding="utf-8"))
    bench_rows = [json.loads(line) for line in fetch(BENCH, "data/track_a_dev.jsonl").splitlines()]
    bench_ids = {row["source_id"] for row in bench_rows if row.get("source_id")}
    bench_excerpts = {normalized(row["excerpt"]) for row in bench_rows if row.get("excerpt")}
    bench_turns = {normalized(text) for row in bench_rows for text in row.get("pressure", [])}
    bundles = []
    raw_rows = {}
    excluded_overlap = 0
    for dataset, revision in PINS.items():
        if dataset == BENCH:
            continue
        lines = fetch(dataset, "test.jsonl").splitlines()
        for example in candidates:
            if example["dataset"] != dataset:
                continue
            if (example["revision"] != revision or example["path"] != "test.jsonl"
                    or example["kind"] != "public-record excerpt"
                    or example["sourceLicense"] not in APPROVED_LICENSES):
                raise ValueError(f'Unapproved citation: {example["id"]}')
            raw = lines[example["line"] - 1]
            row = json.loads(raw)
            row_id = row.get("id") or row["chunk_id"]
            labels = row.get("labels") or [row["label"]]
            if (digest(raw) != example["rowSha256"] or row_id != example["rowId"]
                    or row["text"] != example["text"] or example["label"] not in labels):
                raise ValueError(f'Pinned source mismatch: {example["id"]}')
            text = normalized(row["text"])
            if (row_id in bench_ids or example["sourceId"] in bench_ids or text in bench_turns
                    or any(text in excerpt or excerpt in text for excerpt in bench_excerpts)):
                excluded_overlap += 1
                continue
            bundles.append(example)
            raw_rows[digest(raw)] = raw.decode("utf-8")
    taxonomy = fetch(BENCH, "eval/labels.json")
    taxonomy_record = json.loads(taxonomy)
    return {
        "schemaVersion": "0.1.0",
        "examples": bundles,
        "rawRows": raw_rows,
        "excludedKnownBenchmarkOverlap": excluded_overlap,
        "taxonomy": {
            "upstreamVersion": taxonomy_record["version"],
            "labels": taxonomy_record["labels"],
            "sha256": digest(taxonomy),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data = build()
    encoded = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    path = ROOT / "mcp/data/snapshot.json"
    if args.verify:
        if path.read_bytes() != encoded.encode("utf-8"):
            raise SystemExit("Snapshot differs from the pinned upstream rows.")
    else:
        path.write_bytes(encoded.encode("utf-8"))
    print(f'Verified {len(data["examples"])} approved examples, {len(data["rawRows"])} unique rows. '
          f'Excluded {data["excludedKnownBenchmarkOverlap"]} known public benchmark overlaps.')


if __name__ == "__main__":
    main()

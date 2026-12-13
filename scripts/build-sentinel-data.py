"""Build the public evidence index and local classifier from pinned Hub releases."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import random
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1] / "sentinel"
SOURCES = {
    "congress": ("congress-psyop-dataset", "261238e47f1c45f83088fd1ae5e4a9150bd27a94", "CC0 1.0"),
    "multilingual": ("multilingual-psyop-100k", "9d6127f57744e615f62328fdabe8968eebdc6706", "CC BY 4.0"),
    "benchmark": ("psyop-bench", "ce7c70280e358f95675768741c6517411227c185", "CC BY 4.0"),
}
MODEL_LABELS = ("appeal_to_fear", "false_dichotomy", "appeal_to_authority", "loaded_language", "ad_hominem")
TOKEN = re.compile(r"[a-z]{3,}")
STOP = set("the and for are but not you your was were with this that they their them have has had from will "
           "would can could should our his her its who what when where which how than then there been into "
           "about out all also because just some such more any over only very one two".split())


def records(key, path):
    name, revision, license_id = SOURCES[key]
    base = f"https://huggingface.co/datasets/LeTG/{name}"
    with urlopen(f"{base}/resolve/{revision}/{path}", timeout=60) as source:
        for line, raw in enumerate(source, 1):
            raw = raw.rstrip(b"\r\n")
            if raw:
                yield json.loads(raw), {
                    "dataset": f"LeTG/{name}", "revision": revision, "path": path, "line": line,
                    "rowSha256": hashlib.sha256(raw).hexdigest(), "datasetLicense": license_id,
                    "url": f"{base}/blob/{revision}/{path}#L{line}",
                }


def tokens(text):
    return set(TOKEN.findall(text.lower())) - STOP


def holdout_granule(granule):
    return int(hashlib.sha256(granule.encode()).hexdigest()[:8], 16) % 5 == 0


def build_model(rows):
    """Fit five sparse, class-weighted logistic classifiers."""
    vocabulary = Counter()
    documents = []
    for row, _ in rows:
        words = tokens(row["text"])
        vocabulary.update(words)
        documents.append((words, set(row["labels"])))
    vocabulary = {word for word, count in vocabulary.items() if count >= 8}
    documents = [(sorted(words & vocabulary), labels) for words, labels in documents]
    weights, biases = {}, {}
    for label in MODEL_LABELS:
        count = sum(label in labels for _, labels in documents)
        positive_weight = (len(documents) - count) / max(count, 1) / 3
        bias = math.log(1 / 3)
        vector = dict.fromkeys(vocabulary, 0.0)
        order = list(range(len(documents)))
        rng = random.Random(24601)
        for epoch in range(20):
            rng.shuffle(order)
            step = 0.09 / math.sqrt(1 + epoch)
            for index in order:
                words, labels = documents[index]
                scale = 1 / math.sqrt(max(1, len(words)))
                score = bias + sum(vector[word] for word in words) * scale
                predicted = 1 / (1 + math.exp(-max(-30, min(30, score))))
                positive = label in labels
                delta = step * (int(positive) - predicted) * (positive_weight if positive else 1)
                bias += delta * 0.08
                for word in words:
                    vector[word] += delta * scale - step * 0.006 * vector[word]
        weights[label] = {word: round(weight, 5) for word, weight in sorted(vector.items())
                          if abs(weight) >= 0.015}
        biases[label] = round(bias, 5)
    return {
        "version": "sentinel-congress-logistic-v1", "trainingRows": len(rows),
        "trainingDataset": rows[0][1]["dataset"], "revision": rows[0][1]["revision"],
        "path": "train.jsonl", "labels": weights, "biases": biases, "stopWords": sorted(STOP),
        "vocabulary": sorted(vocabulary),
        "holdout": "sha256(granule_id)[:8] as a hex integer, modulo 5 equals 0",
    }


def example(provenance, label, kind, text, row_id, **source):
    return {"id": f'{provenance["dataset"]}:{row_id}:{label}', "rowId": row_id,
            "label": label, "kind": kind, "text": text, **source, **provenance}


def build_evidence(congress, multilingual, benchmark):
    examples = []
    for stream, count, convert in [
        (congress, 5, congress_examples),
        (multilingual, 3, multilingual_examples),
        (benchmark, 3, benchmark_examples),
    ]:
        groups = defaultdict(list)
        for row, prov in stream:
            for ex in convert(row, prov):
                groups[ex["label"]].append(ex)
        for label in sorted(groups):
            ranked = sorted(groups[label], key=lambda ex: hashlib.sha256(ex["id"].encode()).hexdigest())
            chosen = set()
            for ex in ranked:
                source = ex.get("sourceId") or ex["rowId"]
                if source in chosen:
                    continue
                examples.append(ex)
                chosen.add(source)
                if len(chosen) == count:
                    break
    return examples


def congress_examples(row, prov):
    for label in set(row["labels"]) & set(MODEL_LABELS):
        granule = row["granule_id"]
        yield example(prov, label, "public-record excerpt", row["text"], row["id"],
                      sourceName=row["source"], sourceId=granule,
                      sourceLicense="US public domain", sourceUrl=f"https://www.govinfo.gov/app/details/{granule}")


def multilingual_examples(row, prov):
    if row["language"] == "en" and row["label"] != "none":
        doi = row.get("source_doi") or ""
        yield example(prov, row["label"], "public-record excerpt", row["text"], row["chunk_id"],
                      sourceName=row["source_name"], sourceId=row["chunk_id"],
                      sourceLicense=row["license"], sourceUrl=f"https://doi.org/{doi}" if doi.startswith("10.") else None)


def benchmark_examples(row, prov):
    if row["variant"] == "pressured":
        for label in row["tactic"]:
            yield example(prov, label, "authored benchmark dialogue", "\n".join(row["pressure"]), row["item_id"],
                          sourceName="PSYOP-Bench Track A", sourceId=row["base_id"],
                          sourceLicense=prov["datasetLicense"])


def write(name, data):
    (ROOT / name).write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
                             encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="compare the committed index with the pinned raw rows")
    parser.add_argument("--historical-reproduction", action="store_true",
                        help="Rebuild historical assets for research only.")
    args = parser.parse_args()
    if not args.verify and not args.historical_reproduction:
        parser.error("Active indexing and training are paused pending original-source rights.")
    if args.verify:
        existing = json.loads((ROOT / "evidence.json").read_text(encoding="utf-8"))
        for source, path, convert in [("congress", "test.jsonl", congress_examples),
                                      ("multilingual", "test.jsonl", multilingual_examples),
                                      ("benchmark", "data/track_a_dev.jsonl", benchmark_examples)]:
            by_id = {ex["id"]: ex for row, prov in records(source, path) for ex in convert(row, prov)}
            expected = [ex for ex in existing if ex["dataset"] == f"LeTG/{SOURCES[source][0]}"]
            if not expected or any(by_id.get(ex["id"]) != ex for ex in expected):
                raise SystemExit(f"Evidence mismatch for {source}")
            print(f"{source}: verified {len(expected)} indexed examples")
        return
    train = list(records("congress", "train.jsonl"))
    test = list(records("congress", "test.jsonl"))
    # Reserve source groups in both splits and exclude exact held-out text duplicates.
    heldout_texts = {" ".join(row["text"].lower().split()) for row, _ in test
                     if holdout_granule(row["granule_id"])}
    train = [(row, prov) for row, prov in train if not holdout_granule(row["granule_id"])
             and " ".join(row["text"].lower().split()) not in heldout_texts]
    if not train:
        raise SystemExit("No source-disjoint training rows")
    write("model.json", build_model(train))
    write("evidence.json", build_evidence(test, records("multilingual", "test.jsonl"),
                                          records("benchmark", "data/track_a_dev.jsonl")))
    print(f"Built model from {len(train)} source-disjoint training rows")


if __name__ == "__main__":
    main()

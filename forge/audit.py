"""Read-only streaming audit. Persist only counts and bounded row locators."""

import hashlib, json, sqlite3, tempfile, zipfile
from contextlib import closing
from collections import Counter, defaultdict
from pathlib import Path
from provenance_agent.audit import (
    COMMON,
    CONGRESS_LABELS,
    CONGRESS,
    labels_for,
    normalize,
    BenchmarkRisk,
)
from .study import ROOT


def read(path):
    if path.suffix.lower() == ".parquet":
        import pyarrow.parquet as pq

        with pq.ParquetFile(path) as f:
            for batch in f.iter_batches(batch_size=1024):
                yield from batch.to_pylist()
    elif path.suffix.lower() == ".jsonl":
        with path.open("rb") as f:
            for line in f:
                try:
                    yield json.loads(line)
                except (UnicodeError, ValueError):
                    yield None
    else:
        raise ValueError("Expected .parquet or .jsonl")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fingerprint(value):
    return hashlib.sha256(value.encode()).hexdigest()


class PublicIndex:
    """Downloaded tool contains fingerprints only, no benchmark passages."""

    def __init__(self, record):
        self.ids = set(record["ids"])
        self.windows = set(record["windows"])
        self.starts = set(record["starts"])
        self.exact = set(record["exact"])

    def has_id(self, k):
        return fingerprint(k) in self.ids

    def check(self, key, text):
        flags = []
        if self.has_id(key):
            flags.append("public_benchmark_source_id_overlap")
        words = text.split()
        if any(
            fingerprint(w) in self.starts
            and fingerprint(" ".join(words[i : i + 12])) in self.windows
            for i, w in enumerate(words[:-11])
        ):
            flags.append("public_benchmark_12word_overlap")
        return flags


def benchmark(path):
    if path is None:
        path = ROOT / "downloads/psyop-bench.zip"
        if not path.exists():
            record = json.loads((ROOT / "forge/public.json").read_text())
            return PublicIndex(record), record["sha256"], None
        with zipfile.ZipFile(path) as z:
            rows = [
                json.loads(line) for line in z.read("track_a_items.jsonl").splitlines()
            ]
    else:
        rows = list(read(path))
    texts = [r.get("excerpt") or r.get("text") for r in rows]
    if not texts or not all(isinstance(s, str) and normalize(s) for s in texts):
        raise ValueError("Invalid benchmark")
    ids = {
        str(r.get("source_id") or r.get("chunk_id") or r.get("id") or "") for r in rows
    } - {""}
    return BenchmarkRisk(texts, ids), sha(path), {normalize(t) for t in texts}


def audit(files, reference=None):
    risk, refhash, exact = benchmark(reference)
    counts, labels, train = Counter(), Counter(), Counter()
    samples = defaultdict(list)
    seen_vocab = set()
    inputs = []
    with (
        tempfile.TemporaryDirectory() as temp,
        closing(sqlite3.connect(str(Path(temp) / "seen.db"))) as db,
    ):
        db.execute(
            "create table seen(k blob primary key,split text,annotation text,location text) without rowid"
        )
        for index, (declared, path) in enumerate(files):
            receipt = dict(file=index, split=declared, sha256=sha(path), rows=0)
            inputs.append(receipt)
            for n, r in enumerate(read(path), 1):
                receipt["rows"] = n
                here = f"{index}:{n}"
                if not isinstance(r, dict):
                    r = {}
                    flags = ["invalid_record"]
                else:
                    flags = []
                embedded = str(r.get("split", "")).lower().strip()
                embedded = {
                    "val": "validation",
                    "dev": "validation",
                    "training": "train",
                }.get(embedded, embedded)
                split = embedded if declared == "mixed" else declared
                if split not in ("train", "test", "validation") or (
                    embedded and embedded != split
                ):
                    flags.append("ambiguous_split")
                    split = "unknown"
                multi = "labels" in r
                vocab = CONGRESS_LABELS if multi else COMMON | {"none"}
                tags, issues = labels_for(CONGRESS if multi else "", r)
                flags += issues
                if multi and "label" in r:
                    flags.append("ambiguous_labels")
                clean = not flags
                if clean:
                    labels.update(tags)
                    if split == "train":
                        train.update(tags)
                        seen_vocab.update(vocab)
                text = normalize(r["text"]) if isinstance(r.get("text"), str) else ""
                identity = r.get("chunk_id", r.get("id"))
                key = str(identity).strip() if type(identity) in (str, int) else ""
                if not text:
                    flags.append("empty_text")
                if not key:
                    flags.append("missing_id")
                locator = str(r.get("source_id") or "")
                has_source = (
                    risk.has_id(locator)
                    if exact is None
                    else locator in risk.source_ids
                )
                flags += risk.check(locator if has_source else key, text)
                if split == "train" and not key:
                    flags.append("untraceable_train_id")
                if fingerprint(text) in risk.exact if exact is None else text in exact:
                    flags.append("exact_benchmark_match")
                if not (
                    r.get("source_url") or r.get("granule_id") or r.get("source_id")
                ):
                    flags.append("missing_source_locator")
                annotation = json.dumps(tags)
                for kind, value in [("id", key), ("text", text)]:
                    if not value:
                        continue
                    digest = hashlib.sha256((kind + ":" + value).encode()).digest()
                    old = db.execute(
                        "select split,annotation,location from seen where k=?",
                        (digest,),
                    ).fetchone()
                    if old:
                        flags.append("duplicate_" + kind)
                        if old[0] != split:
                            flags.append("cross_split_" + kind)
                        if old[1] != annotation:
                            flags.append("conflicting_" + kind + "_labels")
                    else:
                        db.execute(
                            "insert into seen values(?,?,?,?)",
                            (digest, split, annotation, here),
                        )
                for flag in set(flags):
                    counts[flag] += 1
                    if len(samples[flag]) < 12:
                        samples[flag].append(here)
                counts["rows"] += 1
                counts["flagged_rows"] += bool(flags)
            if not receipt["rows"]:
                counts["empty_files"] += 1
            if sha(path) != receipt["sha256"]:
                raise RuntimeError("Input changed during audit")
    return dict(
        inputs=inputs,
        benchmark_sha256=refhash,
        counts=counts,
        samples=samples,
        label_counts=labels,
        training_skew=(max(train.values()) / min(train.values()) if train else None),
        valid_train_annotations={k: train[k] for k in sorted(seen_vocab)},
        rights="unverified",
        eligible_for_training=0,
    )

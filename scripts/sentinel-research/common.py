"""Shared fixed-split and metric helpers for Sentinel research."""
import hashlib
import json
from pathlib import Path
from time import perf_counter

LABELS = ("appeal_to_fear", "false_dichotomy", "appeal_to_authority", "loaded_language", "ad_hominem")


def read(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def bucket(row):
    return int(hashlib.sha256(row["granule_id"].encode()).hexdigest()[:8], 16) % 5


def in_scope(row):
    return "none" in row["labels"] or bool(set(row["labels"]) & set(LABELS))


def normalized(row):
    return " ".join(row["text"].lower().split())


def splits(train, test):
    train, test = read(train), read(test)
    reserved = {normalized(row) for rows in (train, test) for row in rows if bucket(row) in (0, 1)}
    train = [row for row in train if bucket(row) not in (0, 1) and normalized(row) not in reserved]
    dev = [row for row in test if bucket(row) == 0 and in_scope(row)]
    # Do not carry identical development text into the independent test.
    dev_text = {normalized(row) for row in dev}
    final = [row for row in test if bucket(row) == 1 and in_scope(row) and normalized(row) not in dev_text]
    return train, dev, final


def timed(function, texts):
    function(texts[0])
    outputs, milliseconds = [], []
    for text in texts:
        start = perf_counter()
        outputs.append(function(text))
        milliseconds.append(1000 * (perf_counter() - start))
    return outputs, latency(milliseconds)


def latency(values):
    values = sorted(values)
    return {f"p{p}Ms": round(values[round((len(values) - 1) * p/100)], 3) for p in (50, 95)}


def measure(scores, rows, threshold):
    tp = fp = fn = benign = flagged = 0
    for values, row in zip(scores, rows, strict=True):
        pred = {label for label, score in zip(LABELS, values, strict=True) if score >= threshold}
        gold = set(row["labels"]) & set(LABELS)
        tp += len(pred & gold)
        fp += len(pred - gold)
        fn += len(gold - pred)
        if "none" in row["labels"]:
            benign += 1
            flagged += bool(pred)
    return dict(tp=tp, fp=fp, fn=fn, precision=tp/(tp+fp) if tp+fp else None,
                recall=tp/(tp+fn) if tp+fn else None, f1=2*tp/(2*tp+fp+fn) if tp+fp+fn else None,
                benign=benign, falsePositiveControls=flagged, benignFpr=flagged/benign if benign else None)


def select(scores, rows, thresholds):
    options = [(measure(scores, rows, t), t) for t in thresholds]
    high_precision = [o for o in options if (o[0]["precision"] or 0) >= .7]
    key = "recall" if high_precision else "f1"
    return max(high_precision or options, key=lambda pair: (pair[0][key] or 0, pair[0]["f1"] or 0, pair[1]))

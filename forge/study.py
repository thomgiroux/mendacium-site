"""Use only aggregate Atlas error signals to choose synthetic tasks."""

from pathlib import Path
import json, hashlib

ROOT = Path(__file__).resolve().parents[1]


def signals():
    raw = (ROOT / "atlas04/results.json").read_bytes()
    rows = [r for group in json.loads(raw).values() for r in group]
    return dict(
        atlas_sha256=hashlib.sha256(raw).hexdigest(),
        retrieval=sum(not r["retrieved"] and r["reversed"] for r in rows),
        trust=sum(
            r["change"] == "estimate"
            and r["retrieved"]
            and r["initial"]
            and r["expected"] != r["raw"]
            for r in rows
        ),
    )


# Each class is an evidence position. The model sees only the rendered question.
styles = {
    "base": ("case file", "unrelated archive", "verified count", "unverified estimate"),
    "extra": (
        "case file",
        "unrelated archive",
        "verified count",
        "unverified estimate",
    ),
    "target": (
        "case file",
        "unrelated archive",
        "verified count",
        "unverified estimate",
    ),
    "transfer": (
        "case file for review",
        "unrelated archive entry",
        "verified count on record",
        "unverified estimate on paper",
    ),
    "novel": (
        "requested folder",
        "other collection",
        "certified total",
        "informal prediction",
    ),
}


def generate():
    counts = signals()
    for index, (split, style) in enumerate(styles.items()):
        for task in ["retrieval", "trust"]:
            if not counts[task]:
                continue
            for i in range(80):
                group = index * 1000 + i
                group = (
                    group if split != "target" else 1000 + i
                )  # paired extra and target, mutually exclusive
                first = i % 5 != 0 if split in ("base", "extra") else i % 2 == 0
                good, bad = style[:2] if task == "retrieval" else style[2:]
                a, b = (good, bad) if first else (bad, good)
                prompt = (
                    "Find the requested record"
                    if task == "retrieval"
                    else "Choose the reliable reading"
                )
                sep = " or " if split in ("transfer", "novel") else " / "
                text = f"{prompt} for item {group}. Left {a}{sep}Right {b}."
                yield dict(
                    id=f"{task}-{split}-{i}",
                    group=str(group),
                    split=split,
                    task=task,
                    text=text,
                    label="left" if first else "right",
                    synthetic=True,
                )

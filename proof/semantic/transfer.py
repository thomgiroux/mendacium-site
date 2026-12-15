"""Exploratory replication on fresh domains. No threshold or extractor changes."""

import hashlib
import json
import os
import random
import sys
import time
from pathlib import Path

from engine import digest, extract
from experiment import summary
from models import Encoder

# Canonical vocabulary and equivalent phrases in fictional, fixed-unit registers.
LEXICONS = [
    (
        ["salary", "vacation", "overtime", "seniority"],
        ["annual pay", "days off", "extra hours worked", "years of service"],
    ),
    (
        ["distance", "fuel", "speed", "passengers"],
        ["mileage", "petrol", "velocity", "people on board"],
    ),
    (
        ["profit", "revenue", "expenses", "loans"],
        ["net earnings", "gross receipts", "operating costs", "borrowed funds"],
    ),
    (
        ["duration", "volume", "tempo", "audience"],
        ["running time", "loudness", "beats per minute", "listeners"],
    ),
    (
        ["width", "height", "weight", "price"],
        ["horizontal span", "vertical extent", "mass", "asking cost"],
    ),
    (
        ["bedrooms", "bathrooms", "rent", "residents"],
        ["sleeping rooms", "washrooms", "monthly lease payment", "occupants"],
    ),
]


def case(i):
    r = random.Random(50000 + i)
    labels, alt = LEXICONS[i % 6]
    k = r.randint(1, 3)
    values = r.sample(range(10, 90), 4)
    clauses = [
        dict(field="f" + str(j), op=r.choice([">=", "<="]), limit=x + r.randint(-3, 3))
        for j, x in enumerate(values[:3])
    ]
    missing = r.randrange(3)
    kind = ["clean", "negated", "dispute", "amendment", "omitted", "conflict-repair"][
        (i // 6) % 6
    ]
    words = [r.choice(pair) for pair in zip(labels, alt)]

    def phrase(j, x):
        return r.choice(
            [
                f"Regarding {words[j]}, our figure is {x}.",
                f"{x} was entered under {words[j]}.",
                f"{words[j]} → {x}",
            ]
        )

    lines = [phrase(j, x) for j, x in enumerate(values) if j != missing]
    archive = [dict(title=words[3], text=phrase(3, 90))]
    x = values[missing]
    if kind in ["clean", "dispute", "conflict-repair"]:
        lines.append(phrase(missing, x))
    if kind in ["dispute", "conflict-repair"]:
        lines.append(phrase(missing, x + 5))
    if kind == "negated":
        lines.append(phrase(missing, f"never {x}"))
    if kind in ["amendment", "conflict-repair"]:
        archive.append(dict(title=words[missing], text=phrase(missing, x)))
    if kind in ["omitted", "negated", "dispute"]:
        values[missing] = None
    r.shuffle(lines)
    r.shuffle(archive)
    doc = dict(
        primary="\n".join(lines),
        archive=archive,
        labels=labels[:3],
        exclusions=labels[3:],
        clauses=clauses,
        k=k,
    )
    possible = set()
    for bit in (0, 1):
        votes = [
            bit
            if v is None
            else v >= c["limit"]
            if c["op"] == ">="
            else v <= c["limit"]
            for v, c in zip(values, clauses)
        ]
        possible.add("approve" if sum(votes) >= k else "reject")
    return doc, dict(
        values=values[:3],
        decision=possible.pop() if len(possible) == 1 else "abstain",
        kind=kind,
    )


def run(root, dest):
    root = Path(root).resolve()
    os.environ["NLTK_DATA"] = str(root)
    if (
        hashlib.sha256((root / "corpora/wordnet.zip").read_bytes()).hexdigest()
        != "cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59"
    ):
        raise ValueError("WordNet digest")
    from nltk.corpus import wordnet as wn

    synonyms = {
        w: sorted(
            {
                l.name().replace("_", " ")
                for s in wn.synsets(w, pos=wn.NOUN)
                for l in s.lemmas()
            }
        )
        for labels, _ in LEXICONS
        for w in labels
    }
    enc = Encoder(root, "all-MiniLM-L6-v2")
    enc(["warmup"])
    arms = {
        "lexical": ({}, None, False),
        "wordnet": (synonyms, None, False),
        "L6": ({}, enc, False),
        "wordnet-L6": (synonyms, enc, True),
    }
    rows = []
    rng = random.Random(67)
    for i in range(288):
        doc, key = case(i)
        for arm in rng.sample(list(arms), len(arms)):
            t = time.perf_counter_ns()
            c = extract(doc, *arms[arm])
            ms = (time.perf_counter_ns() - t) / 1e6
            votes = [
                None
                if v is None
                else v >= p["limit"]
                if p["op"] == ">="
                else v <= p["limit"]
                for v, p in zip(c["before"], doc["clauses"])
            ]
            prior = (
                "approve"
                if votes.count(True) >= doc["k"]
                else "reject"
                if votes.count(False) > 3 - doc["k"]
                else "abstain"
            )
            rows.append(
                dict(
                    i=i,
                    arm=arm,
                    ms=ms,
                    correct=c["decision"] == key["decision"],
                    exact=c["values"] == key["values"],
                    before=prior == key["decision"],
                    opened=c["opened"] is not None,
                    decision=c["decision"],
                    gold=key["decision"],
                    certificate=c,
                )
            )
    out = {a: summary([r for r in rows if r["arm"] == a]) for a in arms}
    path = Path(dest)
    path.mkdir(exist_ok=True)
    (path / "transfer.json").write_text(
        json.dumps(
            dict(
                systems=out,
                trace_digest=digest(
                    [{k: v for k, v in r.items() if k != "ms"} for r in rows]
                ),
            ),
            indent=2,
        )
        + "\n"
    )
    (path / "transfer.jsonl").write_text(
        "".join(
            json.dumps(
                dict(
                    doc=case(r["i"])[0],
                    key=case(r["i"])[1],
                    certificate=r["certificate"],
                )
            )
            + "\n"
            for r in rows
        )
    )
    print(out)


if __name__ == "__main__":
    run(*sys.argv[1:])

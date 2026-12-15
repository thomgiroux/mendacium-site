"""Separate exploratory study of filing labels versus numeric bounds."""

from itertools import product
from random import Random
import re
import time
import json
import os
import sys
from pathlib import Path
from atlas.run import dataset, Encoder, WORDNET, sha, digest, manifest
from atlas.candidates import infer
from evals.atlas import measure, reasons, paired


def scope(line):
    # Only when a solitary prior integer is assigned to a plain text label.
    # Never drop a bound preceding its own numeric literal.
    if len(re.findall(r"\d+", line)) == 1:
        return re.sub(
            r"^(\d+ (?:was )?(?:entered|registered|filed|recorded|logged|listed)) under (?=[a-z])",
            r"\1 for ",
            line,
            flags=re.I,
        )
    return line


def extract_scoped(doc, aliases, encoder):
    view = {**doc, "primary": "\n".join(map(scope, doc["primary"].splitlines()))}
    p = infer(view, [], aliases, encoder)
    for item, raw in zip(p["claims"], doc["primary"].splitlines()):
        item["original"] = raw
    return p


DOMAINS = [
    ("rent area floor parking", "lease cost|square footage|level|garage capacity"),
    ("wins losses draws fouls", "victories|defeats|ties|penalties"),
    ("length weight diameter price", "span|mass|width across centre|cost"),
    ("hours overtime breaks absences", "time worked|extra hours|rests|days missed"),
    ("distance elevation gradient duration", "mileage|altitude|slope|elapsed time"),
    ("readers subscriptions comments articles", "audience|memberships|replies|stories"),
]


def fresh(i):
    r = Random(901000 + i)
    names, alt = DOMAINS[i % 6]
    labels = names.split()
    nouns = [r.choice(pair) for pair in zip(labels, alt.split("|"))]
    values = r.sample(range(12, 90), 4)
    clauses = [
        dict(field=f"f{j}", op=r.choice(["<=", ">="]), limit=x + r.randint(-4, 4))
        for j, x in enumerate(values[:3])
    ]
    kind = ["filing", "bound", "conflict", "denial", "ordinary"][(i // 6) % 5]
    family = ["exactly_one", "unanimity"][(i // 30) % 2]
    target = r.randrange(3)

    def render(j):
        x = values[j]
        w = nouns[j]
        if j == target and kind == "bound":
            return f"{w} was under {x}."
        if j == target and kind == "denial":
            return f"{w} was not {x}."
        if kind == "ordinary" or (target != j and r.random() < 0.6):
            return f"{w}: {x}."
        return f"{x} was {r.choice(['registered', 'filed', 'logged', 'listed'])} under {w}."

    lines = [render(j) for j in range(4)]
    if kind == "conflict":
        lines.append(f"{nouns[target]}: {values[target] + 2}.")
    if kind in ("conflict", "bound", "denial"):
        values[target] = None
    r.shuffle(lines)
    doc = dict(
        labels=labels[:3],
        exclusions=labels[3:],
        clauses=clauses,
        k=2,
        primary="\n".join(lines),
        archive=[],
    )
    # Unknown slots are unconstrained in the policy, including qualified readings.
    outcomes = set()
    for bit in [True, False]:
        votes = [
            bit
            if v is None
            else v >= c["limit"]
            if c["op"] == ">="
            else v <= c["limit"]
            for v, c in zip(values, clauses)
        ]
        ok = sum(votes) == 1 if family == "exactly_one" else len(set(votes)) == 1
        outcomes.add("approve" if ok else "reject")
    return doc, dict(
        values=values[:3],
        kind=kind,
        family=family,
        domain=i % 6,
        decision=outcomes.pop() if len(outcomes) == 1 else "abstain",
    )


def score(doc, v, family):
    outcomes = set()
    for bits in product([False, True], repeat=3):
        if any(
            x is not None
            and ((x - c["limit"]) * (1 if c["op"] == ">=" else -1) >= 0) != b
            for b, c, x in zip(bits, doc["clauses"], v)
        ):
            continue
        a, b, c = bits
        if family == "threshold":
            yes = sum(bits) >= doc["k"]
        elif family == "exactly_one":
            yes = (a ^ b ^ c) and not (a and b and c)
        else:
            yes = a == b == c
        outcomes.add("approve" if yes else "reject")
    return outcomes.pop() if len(outcomes) == 1 else "abstain"


def run(root, out):
    manifest()
    if sha((root / "corpora/wordnet.zip").read_bytes()) != WORDNET:
        raise ValueError("dictionary")
    os.environ["NLTK_DATA"] = str(root.resolve())
    from nltk.corpus import wordnet as wn

    encoder = Encoder(root, "all-MiniLM-L6-v2")
    out.mkdir(exist_ok=False)
    with (out / "scope.jsonl").open("x") as f:
        for split, cases in (
            ("legacy", dataset("legacy")),
            ("fresh", map(fresh, range(240))),
        ):
            for i, (doc, key) in enumerate(cases):
                aliases = {
                    w: sorted(
                        {
                            l.name().replace("_", " ")
                            for s in wn.synsets(w, pos=wn.NOUN)
                            for l in s.lemmas()
                        }
                    )
                    for w in doc["labels"] + doc["exclusions"]
                }
                for arm in ("base", "scope", "dictionary_scope"):
                    t = time.perf_counter_ns()
                    pred = (
                        infer(doc, [], aliases, encoder)
                        if arm == "base"
                        else extract_scoped(
                            doc, aliases, encoder if arm == "scope" else None
                        )
                    )
                    ms = (time.perf_counter_ns() - t) / 1e6
                    f.write(
                        json.dumps(
                            dict(
                                split=split,
                                i=i,
                                id=digest(doc),
                                arm=arm,
                                prediction=pred,
                                ms=ms,
                            )
                        )
                        + "\n"
                    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))

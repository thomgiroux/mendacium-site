"""Last preregistered follow-up. Stable field text and qualifier handling."""

from atlas.run import Encoder, WORDNET, digest, sha, manifest, dataset
from atlas.candidates import infer
from atlas.scope.study import scope
from random import Random
from pathlib import Path
import sys, os, json, time


def consistent(doc, aliases, encoder):
    # Preserve negation and numbers. Link the same noun phrase consistently across wrappers.
    view = {**doc, "primary": "\n".join(map(scope, doc["primary"].splitlines()))}
    pred = infer(
        view, ["context", "focus"] if encoder else ["context"], aliases, encoder
    )
    for item, source in zip(pred["claims"], doc["primary"].splitlines()):
        item["original"] = source
    return pred


REGISTERS = [
    (
        "arrivals departures cancellations delays",
        "incoming trips|outbound trips|cancelled trips|late trips",
    ),
    ("harvest waste fertilizer irrigation", "crop yield|spoilage|plant food|watering"),
    (
        "deposits withdrawals interest balance",
        "money added|money removed|interest earned|remaining funds",
    ),
    (
        "exports imports tariffs freight",
        "goods shipped abroad|goods brought in|duties|shipping charges",
    ),
    (
        "vacancies applicants interviews hires",
        "open positions|candidates|job interviews|new employees",
    ),
    ("attendance donations expenses volunteers", "turnout|gifts|costs|helpers"),
]


def independent(i):
    r = Random(1800000 + i)
    labels, alternates = REGISTERS[i % 6]
    labels = labels.split()
    words = [r.choice(pair) for pair in zip(labels, alternates.split("|"))]
    v = r.sample(range(10, 91), 4)
    target = r.randrange(3)
    family = ["exception", "override"][(i // 60) % 2]
    kind = [
        "bound",
        "clean",
        "dispute",
        "revision",
        "omitted",
        "draft",
        "corrected",
        "reverse",
        "negative",
        "plain",
    ][(i // 6) % 10]
    clauses = [
        dict(field=f"f{j}", op=r.choice([">=", "<="]), limit=x + r.randint(-5, 5))
        for j, x in enumerate(v[:3])
    ]

    def line(j):
        w = words[j]
        if j == target:
            if kind == "bound":
                return f"{w} under {v[j]}"
            if kind == "negative":
                return f"{w} not {v[j]}"
            if kind == "draft":
                return f"Draft {w} {v[j]}"
            if kind == "corrected":
                return f"{w} {v[j] + 2} corrected to {v[j]}"
        if kind == "plain" or (j != target and r.random() < 0.5):
            return f"{w} — {v[j]}"
        return f"{v[j]} registered under {w}"

    lines = [line(j) for j in range(4) if j != target or kind != "omitted"]
    archive = [dict(title=words[3], text=f"{words[3]}: 10")]
    if kind in ("dispute", "revision", "reverse"):
        lines.append(f"The reported {words[target]} was {v[target] + 3}.")
        if kind == "revision":
            archive.append(
                dict(title=words[target], text=f"{words[target]}: {v[target]}")
            )
    if kind in ("bound", "negative", "draft", "dispute", "reverse", "omitted"):
        v[target] = None
    r.shuffle(archive)
    r.shuffle(lines)
    if kind == "reverse":
        lines.reverse()
    doc = dict(
        primary="\n".join(lines),
        clauses=clauses,
        archive=archive,
        labels=labels[:3],
        exclusions=labels[3:],
        k=2,
    )
    possibilities = set()
    for fill in (True, False):
        a, b, c = [
            fill
            if x is None
            else (x >= p["limit"] if p["op"] == ">=" else x <= p["limit"])
            for x, p in zip(v, clauses)
        ]
        ok = (a or b) and not c if family == "exception" else a or (b and not c)
        possibilities.add("approve" if ok else "reject")
    return doc, dict(
        values=v[:3],
        kind=kind,
        family=family,
        decision=possibilities.pop() if len(possibilities) == 1 else "abstain",
        domain=i % 6,
    )


def stream():
    yield from dataset("legacy")
    for i in range(240):
        yield independent(i)


def run(root, dest):
    manifest()
    if sha((root / "corpora/wordnet.zip").read_bytes()) != WORDNET:
        raise ValueError("dictionary")
    os.environ["NLTK_DATA"] = str(root.resolve())
    from nltk.corpus import wordnet as wn

    enc = Encoder(root, "all-MiniLM-L6-v2")
    with dest.open("x") as f:
        for i, (doc, key) in enumerate(stream()):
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
            for arm in ["baseline", "consistent", "lexical"]:
                start = time.perf_counter_ns()
                pred = (
                    infer(doc, [], aliases, enc)
                    if arm == "baseline"
                    else consistent(doc, aliases, enc if arm == "consistent" else None)
                )
                f.write(
                    json.dumps(
                        dict(
                            id=digest(doc),
                            arm=arm,
                            prediction=pred,
                            ms=(time.perf_counter_ns() - start) / 1e6,
                        )
                    )
                    + "\n"
                )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))

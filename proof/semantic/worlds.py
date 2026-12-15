"""Latent records first. Renderer and reference decisions never call extraction code."""

from random import Random
from itertools import product

# Canonical fields, development aliases and reserved aliases
DOMAINS = [
    (
        ["rainfall", "wind speed", "air temperature", "sunlight"],
        [
            "rainfall total",
            "wind speed reading",
            "air temperature reading",
            "sunlight duration",
        ],
        [
            "precipitation",
            "velocity of gusts",
            "ambient degrees Celsius",
            "solar exposure",
        ],
    ),
    (
        ["visitor count", "ticket price", "waiting time", "parking spaces"],
        ["visitor turnout", "ticket cost", "waiting duration", "parking capacity"],
        ["attendance", "admission fee", "minutes spent in line", "car stalls"],
    ),
    (
        ["battery capacity", "screen brightness", "device weight", "memory size"],
        ["battery rating", "screen luminosity", "device mass", "memory capacity"],
        [
            "stored charge",
            "display luminance",
            "how heavy the unit is",
            "RAM available",
        ],
    ),
    (
        ["book sales", "printing cost", "page count", "delivery time"],
        ["books sold", "printing charge", "pages total", "delivery duration"],
        [
            "copies purchased",
            "press expenditure",
            "total numbered sides",
            "shipping delay",
        ],
    ),
]
SHIFTS = ["reference", "format", "vocabulary", "policy", "joint"]
KINDS = [
    "direct",
    "paraphrase",
    "negated",
    "ambiguous",
    "inconsistent",
    "conflict",
    "missing",
    "repair",
    "reconcile",
    "uncertain",
    "scope",
    "correction",
]


def render(i, shift, dev=False):
    r = Random((10000 if dev else 20000) + i)
    names, common, rare = DOMAINS[i % 4]
    vocab = rare if shift in ("joint", "vocabulary") else common
    fmt = shift in ("joint", "format")
    kind = KINDS[(i // 4) % len(KINDS)]
    n = 2 if shift in ("joint", "policy") else r.choice([1, 3])
    limits = r.sample(range(12, 91), 3)
    ops = r.choices(["<=", ">="], k=3)
    values = [x + r.choice([-5, -2, 0, 3, 7]) for x in limits]
    target = r.randrange(3)
    clauses = [dict(field=f"f{j}", op=ops[j], limit=limits[j]) for j in range(3)]
    lines = []

    def write(j, value):
        word = vocab[j] if kind != "direct" or vocab == rare else names[j]
        if fmt:
            return (
                f"Q — {word}? A — {value}"
                if (i // 48 + i) % 2
                else f"| {word.upper()} | {value} |"
            )
        return r.choice(
            [
                f"The {word} came to {value}.",
                f"We recorded {value} for {word}.",
                f"{word.title()}: {value}",
            ]
        )

    for j, x in enumerate(values):
        if j != target or kind in ("direct", "paraphrase"):
            lines.append(write(j, x))
        elif kind in ("conflict", "reconcile"):
            lines.extend([write(j, x), write(j, x + 1)])
        elif kind == "negated":
            lines.append(write(j, f"not {x}"))
        elif kind == "ambiguous":
            lines.append(write(j, f"about {x}"))
        elif kind == "inconsistent":
            lines.append(write(j, f"{x} or {x + 2}"))
        elif kind == "scope":
            lines.append(write(j, x) + " (or " + vocab[3] + " — unclear)")
        elif kind == "correction":
            lines.append(write(j, f"{x + 4} corrected to {x}"))
        elif kind == "uncertain":
            lines.append(write(j, f"possibly {x}"))
    lines.append(write(3, r.randint(10, 99)))
    r.shuffle(lines)
    # Independent peers are separated by newlines. A revision replaces its field only.
    archive = [dict(title=vocab[3], text=write(3, 44))]
    if kind in ("repair", "reconcile"):
        archive.append(dict(title=vocab[target], text=write(target, values[target])))
    elif kind not in ("direct", "paraphrase", "correction"):
        values[target] = None
    r.shuffle(archive)
    doc = dict(
        exclusions=names[3:],
        labels=names[:3],
        clauses=clauses,
        k=n,
        primary="\n".join(lines),
        archive=archive,
    )
    outcomes = set()
    for unknown in product([True, False], repeat=values.count(None)):
        it = iter(unknown)
        votes = [
            next(it) if x is None else (x >= lim if op == ">=" else x <= lim)
            for x, lim, op in zip(values, limits, ops)
        ]
        outcomes.add("approve" if sum(votes) >= n else "reject")
    return doc, dict(
        values=values,
        decision=outcomes.pop() if len(outcomes) == 1 else "abstain",
        kind=kind,
    )

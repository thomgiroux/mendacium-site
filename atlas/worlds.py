"""Synthetic, fixed-unit ledgers. Latent values and policy precede rendering."""

from itertools import product
from random import Random

DEV = [
    ("distance fuel speed passengers", "mileage|petrol|velocity|travellers"),
    ("width height weight price", "horizontal span|vertical extent|mass|cost"),
    ("salary vacation overtime seniority", "wages|leave|extra hours|service length"),
    ("profit revenue expenses loans", "net earnings|turnover|costs|borrowings"),
]
RESERVED = [
    (
        "humidity temperature rainfall wind",
        "air moisture|ambient heat|precipitation|breeze",
    ),
    (
        "sugar sodium protein calories",
        "sweetener|salt content|dietary protein|food energy",
    ),
    (
        "luggage passengers seats flights",
        "baggage|travellers|seating capacity|departures",
    ),
    (
        "brightness contrast resolution thickness",
        "luminance|contrast ratio|pixel density|depth",
    ),
    (
        "tuition enrollment graduates faculty",
        "course fees|student intake|degree recipients|teaching staff",
    ),
    ("defects inventory orders returns", "faults|stock|purchases|refunds"),
]
KINDS = (
    "clean",
    "dispute",
    "tentative",
    "negation",
    "withdrawn",
    "fix",
    "absent",
    "restore",
    "inline",
    "conflicting-units",
)
FAMILIES = ("mandatory", "fallback")


def oracle(doc, values, family):
    possible = set()
    for fill in product([True, False], repeat=values.count(None)):
        unknown = iter(fill)
        votes = [
            next(unknown)
            if x is None
            else (x >= c["limit"] if c["op"] == ">=" else x <= c["limit"])
            for c, x in zip(doc["clauses"], values)
        ]
        a, b, c = votes
        if family == "mandatory":
            ok = a and (b or c)
        elif family == "fallback":
            ok = a or (b and c)
        elif family == "threshold":
            ok = sum(votes) >= doc["k"]
        else:
            raise ValueError(family)
        possible.add("approve" if ok else "reject")
    return possible.pop() if len(possible) == 1 else "abstain"


def generate(i, held=False):
    pool = RESERVED if held else DEV
    domain = i % len(pool)
    epoch = i // len(pool)
    kind = KINDS[epoch % len(KINDS)]
    family = FAMILIES[(epoch // len(KINDS)) % 2] if held else "threshold"
    r = Random((819000 if held else 300000) + i)
    canonical, other = pool[domain]
    labels = canonical.split()
    words = [r.choice(pair) for pair in zip(labels, other.split("|"))]
    values = r.sample(range(12, 90), 4)
    target = r.randrange(3)
    clauses = [
        dict(field=f"f{j}", op=r.choice(["<=", ">="]), limit=x + r.randint(-4, 4))
        for j, x in enumerate(values[:3])
    ]

    def phrase(j, x):
        w = words[j]
        if held:
            return r.choice(
                [f"{w} | {x}", f"The audit lists {x} for {w}.", f"Value of {w} — {x}"]
            )
        return r.choice(
            [f"Our {w} reading was {x}.", f"{w}: {x}", f"Recorded {x} for {w}."]
        )

    lines = [phrase(j, v) for j, v in enumerate(values) if j != target]
    archive = [dict(title=words[3], text=phrase(3, 90))]
    x = values[target]
    if kind in ("clean", "dispute", "fix"):
        lines.append(phrase(target, x))
    if kind in ("dispute", "fix"):
        lines.append(phrase(target, x + 2))
    if kind in ("fix", "restore"):
        archive.append(dict(title=words[target], text=phrase(target, x)))
    if kind == "negation":
        lines.append(phrase(target, f"not {x}"))
    if kind == "withdrawn":
        lines.append(phrase(target, x) + (" [retracted]" if held else " [withdrawn]"))
    if kind == "tentative":
        lines.append(phrase(target, f"proposed {x}"))
    if kind == "inline":
        lines.append(phrase(target, f"{x + 4} corrected to {x}"))
    if kind == "conflicting-units":
        lines.append(phrase(target, f"{x} or {x * 1000} (unit unclear)"))
    if kind not in ("clean", "inline", "fix", "restore"):
        values[target] = None
    r.shuffle(lines)
    r.shuffle(archive)
    doc = dict(
        labels=labels[:3],
        exclusions=labels[3:],
        primary="\n".join(lines),
        archive=archive,
        clauses=clauses,
        k=r.randint(1, 3),
    )
    return doc, dict(
        values=values[:3],
        decision=oracle(doc, values[:3], family),
        kind=kind,
        family=family,
        domain=domain,
    )

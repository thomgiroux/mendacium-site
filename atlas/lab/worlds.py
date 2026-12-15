"""Development generators. Each pair shares a latent world and changes one source."""

from random import Random
from itertools import product

TRAIN = [
    "income spending savings debt|money received,money paid,money retained,money owed",
    "admissions discharges transfers capacity|new patients,patients leaving,patients moved,available beds",
    "assets liabilities equity turnover|owned resources,amounts owed,owner stake,sales",
    "rent mortgage insurance taxes|monthly lease,home loan,coverage premium,public levies",
    "imports exports shipments tariffs|goods bought overseas,goods sold abroad,consignments,duties",
    "hires resignations promotions layoffs|starters,voluntary exits,advancements,job cuts",
    "temperature humidity wind sunlight|air heat,moisture,gust speed,solar exposure",
    "salary vacation overtime seniority|annual pay,leave,extra hours,years served",
    "distance speed fuel passengers|mileage,velocity,petrol,travellers",
    "inventory defects orders returns|stock,faults,purchases,refunds",
    "duration volume tempo audience|running time,loudness,beats per minute,listeners",
    "tuition graduates enrollment faculty|school fees,degree recipients,student intake,teachers",
    "profit expenses revenue loans|earnings,costs,gross receipts,borrowings",
    "length height weight price|horizontal span,vertical extent,mass,cost",
]
VALID = [
    "loans grants donations fees|borrowed funds,awards,gifts,charges",
    "births deaths immigration emigration|newborns,lives lost,people moving in,people moving out",
    "revenue costs margin refunds|sales proceeds,operating outlay,profit ratio,customer repayments",
    "reservations cancellations attendance capacity|bookings,withdrawn bookings,turnout,maximum occupancy",
    "bedrooms bathrooms rent residents|sleeping rooms,washrooms,lease payment,occupants",
    "sugar protein calories sodium|sweetener,dietary protein,food energy,salt",
    "wins losses draws penalties|victories,defeats,ties,fouls",
    "battery memory brightness resolution|stored charge,RAM,luminance,pixel density",
]


def oracle(doc, values, allowed):
    outcomes = set()
    for fill in product([0, 1], repeat=values.count(None)):
        unknown = iter(fill)
        bits = tuple(
            next(unknown)
            if x is None
            else int(x >= c["limit"] if c["op"] == ">=" else x <= c["limit"])
            for c, x in zip(doc["clauses"], values)
        )
        outcomes.add("approve" if bits in allowed else "reject")
    return outcomes.pop() if len(outcomes) == 1 else "abstain"


def pair(i, domain, seed, allowed, layout):
    r = Random(seed + i)
    words, alt = domain.split("|")
    labels = words.split()
    terms = [r.choice([a, b, b]) for a, b in zip(labels, alt.split(","))]
    values = r.sample(range(13, 90), 4)
    target = r.randrange(3)
    clauses = [
        dict(field=f"f{j}", op=r.choice([">=", "<="]), limit=x + r.randint(-4, 4))
        for j, x in enumerate(values[:3])
    ]
    kind = ["conflict", "missing", "revision", "negation", "paraphrase", "irrelevant"][
        i % 6
    ]
    lines = [r.choice(layout).format(w=term, x=x) for term, x in zip(terms, values)]
    for variant in range(2):
        truth = values[:3]
        parts = list(enumerate(lines))
        archive = [dict(title=terms[3], text=f"{terms[3]}: 11")]
        if variant:
            if kind in ("conflict", "revision"):
                parts.append(
                    (
                        target,
                        r.choice(layout).format(w=terms[target], x=truth[target] + 8),
                    )
                )
                if kind == "revision":
                    archive.append(
                        dict(
                            title=terms[target],
                            text=f"{terms[target]}: {truth[target]}",
                        )
                    )
                else:
                    truth[target] = None
            elif kind == "missing":
                parts.pop(target)
                truth[target] = None
            elif kind == "negation":
                parts[target] = (target, f"{terms[target]}: not {truth[target]}")
                truth[target] = None
            elif kind == "paraphrase":
                parts[target] = (target, f"{labels[target]}: {truth[target]}")
            else:
                parts.pop()
        r.shuffle(parts)
        r.shuffle(archive)
        doc = dict(
            labels=labels[:3],
            exclusions=labels[3:],
            clauses=clauses,
            primary="\n".join(line for _, line in parts),
            archive=archive,
            k=2,
        )
        yield (
            doc,
            dict(
                values=truth,
                decision=oracle(doc, truth, allowed),
                fields=[j for j, _ in parts],
                kind=kind if variant else "clean",
            ),
        )


def development(split):
    domains, seed, n = (TRAIN, 730000, 168) if split == "train" else (VALID, 740000, 96)
    for i in range(n):
        allowed = [bits for bits in product([0, 1], repeat=3) if sum(bits) >= 2]
        yield from pair(
            i,
            domains[(i // 6) % len(domains)],
            seed,
            allowed,
            [
                "{w}: {x}",
                "{x} registered under {w}",
                "Our {w} reading was {x}.",
                "{x} entered under {w}",
            ],
        )

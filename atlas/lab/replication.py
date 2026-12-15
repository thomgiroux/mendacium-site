"""Third independent trial for the incident follow-up. No search or updates."""

import json, gzip, sys
from pathlib import Path
from itertools import product
from .challenge import infer, evaluate
from .confirm import judge
from .evidence import Evidence
from .worlds import pair

DOMAINS = [
    "intake discharge storage leakage|inflow,outflow,stored volume,water lost",
    "principal payments fees arrears|original loan,instalments,charges,overdue amount",
    "purchase sale dividend commission|acquisition,disposal,shareholder income,broker fee",
    "enquiries applications offers acceptances|questions,submissions,invitations,confirmations",
    "damage repairs labour materials|losses,restoration,work hours,supplies",
    "readers writers edits reviews|audience,authors,revisions,assessments",
]


def fresh():
    allowed = [
        x for x in product([0, 1], repeat=3) if x[2] or x[:2] in ((0, 0), (1, 1))
    ]
    for i in range(72):
        for d, k in pair(
            i,
            DOMAINS[(i // 6) % 6],
            2630000,
            allowed,
            ["{w} — {x}", "{x} filed under {w}", "{w} reading: {x}"],
        ):
            if k["kind"] == "missing":
                j = k["values"].index(None)
                w = d["labels"][j]
                d["archive"].append(dict(title=w, text=f"{w}: 32"))
                k["values"][j] = 32
                k["kind"] = "restore"
                from .worlds import oracle

                k["decision"] = oracle(d, k["values"], allowed)
            yield d, dict(k, family="equivalence")


def run(root, out):
    out.mkdir()
    votes = out / "replication.jsonl"
    infer(votes, True, fresh)
    e = Evidence(root)
    data = dict(equivalence=[e.prepare(d, k) for d, k in fresh()])
    (out / "replication.gz").write_bytes(
        gzip.compress(json.dumps(data).encode(), mtime=0)
    )
    print(evaluate(data, votes, True, True, fresh))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

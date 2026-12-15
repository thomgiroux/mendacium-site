"""Isolated final evaluation on a frozen candidate. No synthesis imports this module."""

import json, gzip, sys
from pathlib import Path
from itertools import product, combinations
from .reserve import reserve, FAMILIES
from .search import predict, metrics, violations
from .evidence import Evidence
from atlas.run import ROOT, digest
from atlas.consistency.trial import stream

HERE = Path(__file__).parent


def judge(item, values):
    doc = item["doc"]
    family = item["key"]["family"]
    outcomes = set()
    for a, b, c in product([False, True], repeat=3):
        if any(
            v is not None
            and bit != ((v - p["limit"]) * (1 if p["op"] == ">=" else -1) >= 0)
            for v, p, bit in zip(values, doc["clauses"], (a, b, c))
        ):
            continue
        ok = {
            "equivalence": c or a == b,
            "threshold": sum((a, b, c)) >= doc["k"],
            "override": a or (b and not c),
            "exception": (a or b) and not c,
            "odd": a ^ b ^ c,
            "conditional": (a and b) or (not a and c),
        }[family]
        outcomes.add("approve" if ok else "reject")
    return outcomes.pop() if len(outcomes) == 1 else "abstain"


def selection():
    root = HERE / "archive/main"
    memory = [json.loads(x) for x in (root / "memory.jsonl").read_text().splitlines()]
    chosen = json.loads((root / "selected.json").read_text())
    if digest(memory) != chosen["memory"] or not any(
        x["code"] == chosen["program"] and x["status"] != "rejected" for x in memory
    ):
        raise ValueError("selection drift")
    return chosen["program"]


def collect(root, out):
    program = selection()
    out.mkdir(exist_ok=False)
    encoder = Evidence(root)
    ledger = json.loads(
        gzip.decompress((ROOT / "atlas/frozen/ledger.json.gz").read_bytes())
    )
    grouped = {}
    for i, (doc, key) in enumerate(stream()):
        entry = ledger["three"][3 * i + 1]
        if entry["id"] != digest(doc) or entry["arm"] != "consistent":
            raise ValueError("regression drift")
        item = encoder.prepare(doc, key, entry["prediction"]["values"])
        grouped.setdefault(key["family"], []).append(item)
    for family in FAMILIES:
        grouped[family] = [encoder.prepare(d, k) for d, k in reserve(family)]
    (out / "evaluation.gz").write_bytes(
        gzip.compress(json.dumps(grouped).encode(), mtime=0)
    )
    print(json.dumps(review(grouped, program), indent=2))


def review(grouped, program):
    results = {}
    incidents = []
    for group, items in grouped.items():
        if any(judge(x, x["key"]["values"]) != x["key"]["decision"] for x in items):
            raise ValueError("gold mismatch")
        base = [dict(values=x["baseline"]) for x in items]
        candidate = predict(program, items)
        m, s, n = (
            metrics(items, p, judge) for p in (base, predict(3, items), candidate)
        )
        if group not in FAMILIES:
            for z in (m, s, n):
                z["paired_correct"] = 0
        reasons = violations(m, n)
        if group in FAMILIES and n["exact"] <= m["exact"]:
            reasons.append("no exact improvement")
        results[group] = dict(baseline=m, seed=s, selected=n, reject=reasons)
        if group == "override":
            for item, p in zip(items, candidate):
                gold = item["key"]
                if (
                    judge(item, item["baseline"]) == "approve"
                    and gold["decision"] != "approve"
                ):
                    incidents.append(
                        dict(
                            expected=gold["decision"],
                            observed=judge(item, p["values"]),
                            exact=p["values"] == gold["values"],
                            source=digest(item["doc"]),
                        )
                    )
    if len(incidents) != 2:
        raise ValueError("incident count")
    return dict(
        results=results,
        incidents=incidents,
        status="rejected"
        if any(g["reject"] for g in results.values())
        else "review only",
    )


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))

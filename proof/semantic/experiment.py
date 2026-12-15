"""Paired, fixed-budget trial. Each prediction receives only the public document."""

import sys, json, time, statistics, math, random
from pathlib import Path
from worlds import DOMAINS, SHIFTS, render
from engine import extract, decide, digest
from models import MODELS, Encoder


def trial(root, dev):
    aliases = {
        label: [alias]
        for names, seen, _ in DOMAINS
        for label, alias in zip(names, seen)
    }
    systems = {"lexical": (None, False)}
    for name in MODELS:
        model = Encoder(root, name)
        model(["warmup"])
        systems[name] = (model, False)
        systems["hybrid-" + name] = (model, True)
    rows = []
    rng = random.Random(712)
    for i in range(96 if dev else 240):
        for shift in ["reference"] if dev else SHIFTS:
            doc, key = render(i, shift, dev)
            for name in rng.sample(list(systems), len(systems)):
                start = time.perf_counter_ns()
                cert = extract(doc, aliases, *systems[name])
                elapsed = (time.perf_counter_ns() - start) / 1e6
                correct = cert["decision"] == key["decision"]
                rows.append(
                    dict(
                        i=i,
                        shift=shift,
                        kind=key["kind"],
                        arm=name,
                        ms=elapsed,
                        correct=correct,
                        exact=cert["values"] == key["values"],
                        before=decide(doc, cert["before"]) == key["decision"],
                        opened=cert["opened"] is not None,
                        decision=cert["decision"],
                        gold=key["decision"],
                        certificate=cert,
                    )
                )
    return rows


def summary(rows):
    n = len(rows)

    def rate(pred):
        return round(sum(map(pred, rows)) / n, 4)

    negatives = [r for r in rows if r["gold"] != "approve"]
    errors = sum(r["decision"] == "approve" for r in negatives)
    return dict(
        n=n,
        accuracy=rate(lambda r: r["correct"]),
        exact=rate(lambda r: r["exact"]),
        coverage=rate(lambda r: r["decision"] != "abstain"),
        abstention=rate(lambda r: r["decision"] == "abstain"),
        false_accepts=errors,
        non_approvals=len(negatives),
        far=round(errors / len(negatives), 4) if negatives else None,
        without_recovery=rate(lambda r: r["before"]),
        lookup=rate(lambda r: r["opened"]),
        median_ms=round(statistics.median(r["ms"] for r in rows), 4),
        p95_ms=round(sorted(r["ms"] for r in rows)[math.ceil(n * 0.95) - 1], 4),
    )


def report(rows):
    result = {}
    for arm in sorted(set(r["arm"] for r in rows)):
        subset = [r for r in rows if r["arm"] == arm]
        out = result[arm] = {}
        for field in ["shift", "kind"]:
            out[field] = {
                v: summary([r for r in subset if r[field] == v])
                for v in sorted(set(r[field] for r in subset))
            }
        out["all"] = summary(subset)
        if "joint" in out["shift"]:
            ref = {r["i"]: r for r in subset if r["shift"] == "reference"}
            out["format_flip"] = sum(
                r["decision"] != ref[r["i"]]["decision"]
                for r in subset
                if r["shift"] == "format"
            )

            def joint(name):
                return {
                    r["i"]: r["correct"]
                    for r in rows
                    if r["arm"] == name and r["shift"] == "joint"
                }

            a, b = joint(arm), joint("lexical")
            wins = sum(a[k] and not b[k] for k in a)
            loss = sum(b[k] and not a[k] for k in a)
            n = wins + loss
            out["paired_joint"] = dict(
                wins=wins,
                losses=loss,
                exact_p=min(
                    1,
                    2 * sum(math.comb(n, i) for i in range(min(wins, loss) + 1)) / 2**n,
                ),
            )
    return result


if __name__ == "__main__":
    mode, root, dest = sys.argv[1:]
    if mode not in ("dev", "test"):
        raise SystemExit("choose dev or test")
    rows = trial(root, mode == "dev")
    path = Path(dest)
    path.mkdir(exist_ok=True)
    (path / "traces.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    results = report(rows)
    (path / "semantic.json").write_text(
        json.dumps(
            dict(
                split=mode,
                trace_digest=digest(
                    [{k: v for k, v in r.items() if k != "ms"} for r in rows]
                ),
                systems=results,
            ),
            indent=2,
        )
        + "\n"
    )
    for arm, data in results.items():
        print(arm, data["all"])

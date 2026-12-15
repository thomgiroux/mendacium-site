"""Offline replay. Never deploy, train, modify a baseline or write to public routes."""

from pathlib import Path
from atlas.consistency.trial import stream as consistency_cases
import json, gzip, subprocess, sys
from atlas.run import ROOT, manifest, sha, digest, dataset, row, propose
from atlas.candidates import rewrite
from atlas.scope.study import fresh, score, scope
from evals.atlas import measure, reasons, paired

HERE = ROOT / "atlas"


def require(ok):
    if not ok:
        raise ValueError("Atlas replay mismatch")


def group(x, y):
    base, new = measure(x), measure(y)
    return dict(
        baseline=base, candidate=new, reject=reasons(base, new), paired=paired(x, y)
    )


def collect(ledger):
    stream = []

    def replay(doc, key, entry, features, second=False):
        require(digest(doc) == entry["id"])
        p = entry["prediction"]
        view = {
            **doc,
            "primary": "\n".join(
                rewrite(scope(t) if "scope" in features else t, features)
                for t in doc["primary"].splitlines()
            ),
        }
        data = row(
            doc, {**key, "family": "threshold"} if second else key, p, entry["ms"]
        )
        if second:
            data["family"] = key["family"]
            if key["family"] in ("exception", "override"):
                v = [
                    None
                    if x is None
                    else x >= c["limit"]
                    if c["op"] == ">="
                    else x <= c["limit"]
                    for x, c in zip(p["values"], doc["clauses"])
                ]

                def rule(bit):
                    a, b, c = [bit if j is None else j for j in v[:2]] + [
                        not bit if v[2] is None else v[2]
                    ]
                    return (
                        ((a and not c) or (b and not c))
                        if key["family"] == "exception"
                        else ((a or b) and (a or not c))
                    )

                answer = (
                    "approve" if rule(False) else "abstain" if rule(True) else "reject"
                )
            else:
                answer = score(doc, p["values"], key["family"])
            data.update(
                decision=answer,
                covered=answer != "abstain",
                correct=answer == data["gold"],
                false=answer == "approve" and data["gold"] != "approve",
            )
        else:
            require(data == entry)
        stream.append(
            json.dumps(
                dict(
                    doc=doc,
                    key=key,
                    view=view,
                    hash=digest(view),
                    pred=p,
                    decision=data["decision"],
                    nli="nli" in features,
                )
            )
        )
        return data

    lock = ledger["lock"]
    protocol = json.loads(json.dumps(manifest()))
    protocol["python"] = lock["protocol"]["python"]
    require(protocol == lock["protocol"])

    def batch(split, features):
        name = split + "-" + ("-".join(features) or "baseline")
        return [
            replay(doc, key, r, features)
            for (doc, key), r in zip(dataset(split), ledger[name], strict=True)
        ]

    current = batch("dev", [])
    tried = set()
    active = []
    dev = [dict(features=[], metrics=measure(current))]
    for _ in range(3):
        feature = propose(measure(current), tried)
        tried.add(feature)
        trial = active + [feature]
        candidate = batch("dev", trial)
        result = group(current, candidate)
        dev.append(
            dict(
                features=trial,
                metrics=result["candidate"],
                reject=result["reject"],
                paired=result["paired"],
            )
        )
        if not result["reject"]:
            current, active = candidate, trial
    require(
        active == lock["selected"]
        and sha(json.dumps(dev, sort_keys=True, indent=2).encode()) == lock["dev"]
    )
    first = {}
    for split in ("legacy", "held"):
        b, a = batch(split, []), batch(split, active)
        for family in sorted({x["family"] for x in b}):
            first[family] = group(
                *[[r for r in rows if r["family"] == family] for rows in [b, a]]
            )
        if split == "held":
            first["combined"] = group(b, a)
    second = {}
    iterator = iter(ledger["scope"])
    for split, docs in [
        ("legacy", dataset("legacy")),
        ("fresh", map(fresh, range(240))),
    ]:
        arms = {name: [] for name in ("base", "scope", "dictionary_scope")}
        for i, (doc, key) in enumerate(docs):
            for arm, rows in arms.items():
                entry = next(iterator)
                require((split, i, arm) == (entry["split"], entry["i"], entry["arm"]))
                rows.append(
                    replay(doc, key, entry, [] if arm == "base" else ["scope"], True)
                )
        for name in sorted({r["family"] for r in arms["base"]}):
            x, y, z = [
                [r for r in rows if r["family"] == name] for rows in arms.values()
            ]
            second[name] = {**group(x, y), "dictionary": measure(z)}
    require(next(iterator, None) is None)
    third = {}
    iterator = iter(ledger["three"])
    arms = {name: [] for name in ("baseline", "consistent", "lexical")}
    for doc, key in consistency_cases():
        for arm, rows in arms.items():
            entry = next(iterator)
            require(arm == entry["arm"])
            rows.append(
                replay(
                    doc,
                    key,
                    entry,
                    [] if arm == "baseline" else ["scope", "context"],
                    True,
                )
            )
    require(next(iterator, None) is None)
    for name in sorted({r["family"] for r in arms["baseline"]}):
        x, y, z = [[r for r in rows if r["family"] == name] for rows in arms.values()]
        third[name] = {**group(x, y), "dictionary": measure(z)}
    subprocess.run(
        ["node", str(HERE / "replay/review.mjs")],
        input="\n".join(stream),
        text=True,
        check=True,
    )

    def status(groups):
        return (
            "rejected"
            if any(x["reject"] for name, x in groups.items() if name != "combined")
            else "eligible for review"
        )

    return dict(
        version="0.1",
        synthetic=True,
        traces=len(stream),
        development=dev,
        first=first,
        scope=second,
        consistency=third,
        final=status(third),
        consistency_source=sha((HERE / "consistency/trial.py").read_bytes()),
        selection=status(first),
        followup=status(second),
        protocol=lock["protocol"],
        evidence_sha256=digest(ledger),
        scope_source=sha((HERE / "scope/study.py").read_bytes()),
    )


def markdown(r):
    lines = [
        "# Atlas v0.1 synthetic run",
        "",
        f"First proposal **{r['selection']}**. Scope follow-up **{r['followup']}**. Consistency **{r['final']}**. Human review required.",
        "",
        "|Study and family|Exact baseline → proposal|Decision accuracy|Coverage|False approvals|Gate|",
        "|---|---|---|---|---|---|",
    ]
    for study in ("first", "scope", "consistency"):
        for family, g in r[study].items():
            if family == "combined":
                continue
            b, c = g["baseline"], g["candidate"]
            values = [
                f"{b[k]:.1%} → {c[k]:.1%}" for k in ("exact", "accuracy", "coverage")
            ]
            lines.append(
                "|"
                + "|".join(
                    [
                        study + " / " + family,
                        *values,
                        f"{b['false_approvals']} → {c['false_approvals']} of {b['nonapprovals']}",
                        ", ".join(g["reject"]) or "pass",
                    ]
                )
                + "|"
            )
    return "\n".join(lines) + "\n"


def export(folder):
    ledger = {"lock": json.loads((folder / "one/lock.json").read_text())}
    for f in [
        *sorted((folder / "one").glob("*.jsonl")),
        folder / "two/scope.jsonl",
        folder / "three.jsonl",
    ]:
        ledger[f.stem] = [json.loads(line) for line in f.read_text().splitlines()]
    report = collect(ledger)
    dest = folder / "review-all"
    dest.mkdir()
    (dest / "ledger.json.gz").write_bytes(
        gzip.compress(json.dumps(ledger, separators=(",", ":")).encode(), mtime=0)
    )
    (dest / "findings.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n"
    )
    (dest / "summary.md").write_text(markdown(report))
    print(markdown(report))


def verify():
    ledger = json.loads(gzip.decompress((HERE / "frozen/ledger.json.gz").read_bytes()))
    require(ledger["lock"] == json.loads((HERE / "frozen/lock.json").read_text()))
    require(sha((HERE / "frozen/dev.json").read_bytes()) == ledger["lock"]["dev"])
    report = collect(ledger)
    require(json.loads((HERE / "findings.json").read_text()) == report)
    require(markdown(report) == (HERE / "summary.md").read_text())
    print(markdown(report))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        verify()
    else:
        export(Path(sys.argv[1]))

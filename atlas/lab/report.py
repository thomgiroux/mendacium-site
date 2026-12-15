"""Re-score every stored program and render review files outside the site."""

import json, gzip, sys, tempfile
from pathlib import Path
from .search import (
    predict,
    metrics,
    judge as devjudge,
    violations,
    fitness,
    evolve,
    name,
)
from .confirm import HERE, review, selection, judge, reserve, FAMILIES
from .challenge import evaluate
from .replication import fresh
from .discover import discover
from atlas.run import digest, sha, ROOT
from atlas.consistency.trial import stream

A = HERE / "archive"


def require(ok):
    if not ok:
        raise ValueError("replay mismatch")


def audit_archive(directory, repeat=False):
    rows = [
        json.loads(x) for x in (directory / "memory.jsonl").read_text().splitlines()
    ]
    split_dir = directory if directory.name != "continuation" else A / "main"
    splits = json.loads(gzip.decompress((split_dir / "development.gz").read_bytes()))
    selected = json.loads((directory / "selected.json").read_text())
    require(selected["memory"] == digest(rows) and selected["scope"] == digest(splits))
    by_id = {}
    for row in rows:
        require(
            row["id"] == digest(row["code"])
            and row["id"] not in by_id
            and row["scope"] == selected["scope"]
        )
        for split, batch in zip(["train", "validation"], splits):
            require(metrics(batch, predict(row["code"], batch), devjudge) == row[split])
        if row["parent"]:
            parent = by_id[row["parent"]]
            why = violations(parent["validation"], row["validation"])
            for field in ["train", "validation"]:
                if fitness(row[field]) <= fitness(parent[field]):
                    why.append("no " + field + " gain")
            require(
                why == row["reasons"]
                and row["status"] == ("rejected" if why else "retained")
            )
        by_id[row["id"]] = row
    if repeat:
        with tempfile.TemporaryDirectory() as tmp:
            require(
                evolve(*splits, Path(tmp), historical=directory.name == "main")
                == selected
            )
    return rows, splits


def build():
    history = {}
    for study in ("pilot", "main", "continuation"):
        rows, splits = audit_archive(A / study, study != "pilot")
        history[study] = rows
    programs = selection()
    examples = discover(splits[0], programs)
    data = json.load(gzip.open(A / "evaluation.gz"))
    expected = {family: list(reserve(family)) for family in FAMILIES}
    legacy = json.load(gzip.open(ROOT / "atlas/frozen/ledger.json.gz"))["three"]
    for i, (doc, key) in enumerate(stream()):
        group = key["family"]
        j = len(expected.setdefault(group, []))
        require(data[group][j]["baseline"] == legacy[3 * i + 1]["prediction"]["values"])
        expected[group].append((doc, key))
    replica = json.load(gzip.open(A / "replication.gz"))
    for family, items in {**data, **replica}.items():
        source = fresh() if family == "equivalence" else expected[family]
        for (doc, key), entry in zip(source, items, strict=True):
            require(
                doc == entry["doc"]
                and key == entry["key"]
                and judge(entry, key["values"]) == key["decision"]
            )
    follow = {}
    for mode, rev, repair in [
        ("direct", False, False),
        ("inverse", True, False),
        ("recovery", True, True),
    ]:
        follow[mode] = evaluate(
            data, A / ("inverse.jsonl" if rev else "votes.jsonl"), rev, repair
        )
    extra = evaluate(replica, A / "replication.jsonl", True, True, fresh)["results"][
        "equivalence"
    ]
    batch = replica["equivalence"]
    extra["baseline"] = metrics(
        batch, [dict(values=i["baseline"]) for i in batch], judge
    )
    extra["without_votes"] = metrics(batch, predict(programs, batch), judge)
    if extra["metrics"]["exact"] <= extra["baseline"]["exact"]:
        extra["reject"].append("no exact gain")
    return dict(
        version="0.2",
        runs=history,
        selected=name(programs),
        evaluation=review(data, programs),
        followup=follow,
        replication=extra,
        probes=examples["variants"],
        witnesses=len(examples["minimal"]),
        hashes={
            str(f.relative_to(A)): sha(f.read_bytes())
            for f in sorted(A.rglob("*"))
            if f.is_file()
        },
    ), examples


def table_row(label, m):
    return f"|{label}|{m['exact']}/{m['n']}|{m['correct']}|{m['covered']}|{m['false']}/{m['negatives']}|{m['wrong']}|{m['missing']}|"


def markdown(report):
    text = [
        "# Atlas 0.2 experiment record",
        "",
        "Local synthetic research only. No proposal changes baseline decisions.",
        "",
    ]
    for study, history in report["runs"].items():
        text.append(f"## {study.title()} search")
        text.append("")
        for step in sorted({r["cycle"] for r in history}):
            trials = [r for r in history if r["cycle"] == step]
            if not step:
                text.append(
                    f"Seed linked {trials[0]['validation']['exact']} complete validation documents of {trials[0]['validation']['n']}."
                )
                continue
            kept = [x for x in trials if x["status"] == "retained"]
            text.append(
                f"\nCycle {step} tested {len(trials)} programs derived from {trials[0]['errors']} training link errors. {len(kept)} survived."
            )
            for x in kept:
                text.append(
                    f"\n- `{name(x['code'])}` recovered {x['validation']['exact']} complete vectors. {x['hypothesis']}"
                )
        text.append("")
    text += [
        "## Independent replay",
        "",
        f"Selected expression `{report['selected']}`. Final disposition **{report['evaluation']['status']}**.",
        f"Deleting lines from training controls exposed {report['witnesses']} parent documents with at least one false approval among {report['probes']} tested subsets.",
        "",
        "|Family and system|Exact|Correct|Covered|False / non-approvals|Wrong fields|Missing fields|",
        "|---|---|---|---|---|---|---|",
    ]
    for group, entry in report["evaluation"]["results"].items():
        for arm in ["baseline", "seed", "selected"]:
            text.append(table_row(group + " " + arm, entry[arm]))
        for mode, test in report["followup"].items():
            if group in test["results"]:
                text.append(
                    table_row(group + " " + mode, test["results"][group]["metrics"])
                )
    for arm in ["baseline", "without_votes", "metrics"]:
        text.append(table_row("equivalence " + arm, report["replication"][arm]))
    text += ["", "## Regression decisions", ""]
    for family, entry in report["evaluation"]["results"].items():
        if entry["reject"]:
            text.append(
                f"- {family} blocked selection on {', '.join(entry['reject'])}."
            )
    for mode, entry in report["followup"].items():
        reasons = [
            k + " (" + ", ".join(v["reject"]) + ")"
            for k, v in entry["results"].items()
            if v["reject"]
        ]
        text.append(
            f"- {mode} matched {sum(x['exact'] for x in entry['incidents'])}/2 incident vectors. "
            + (
                "Regressions in " + ", ".join(reasons)
                if reasons
                else "Passed the published regression checks only."
            )
        )
    text.append(
        "- Equivalence replication "
        + (
            "blocked by " + ", ".join(report["replication"]["reject"])
            if report["replication"]["reject"]
            else "passed this family only"
        )
        + "."
    )
    return "\n".join(text) + "\n"


def main(out=None):
    report, examples = build()
    files = {
        "lab.json": json.dumps(report, indent=2, sort_keys=True) + "\n",
        "experiments.md": markdown(report),
        "witnesses.json": json.dumps(examples, indent=2, sort_keys=True) + "\n",
    }
    if out:
        out.mkdir()
        for f, s in files.items():
            (out / f).write_text(s)
    else:
        for f, s in files.items():
            require((HERE / f).read_text() == s)
    print(files["experiments.md"][-850:])


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)

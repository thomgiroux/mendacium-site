"""Development only. Search never receives published regressions or fresh test material."""

import json, sys, gzip
from pathlib import Path
from .evidence import NAMES, Evidence, resolve
from .worlds import development
from .sandbox import isolated
from atlas.run import digest, decision


def name(tree):
    if type(tree) is int:
        return NAMES[tree]
    op, left, right = tree
    return f"{op}({name(left)}, {name(right)})"


def predict(program, batch):
    raw = isolated(
        width=len(NAMES),
        program=program,
        rows=[f for item in batch for f in item["features"]],
    )
    start = 0
    result = []
    for item in batch:
        end = start + len(item["features"])
        result.append(resolve(item, raw[start:end]))
        start = end
    if start != len(raw):
        raise ValueError("prediction length")
    return result


def metrics(batch, preds, judge):
    exact = accuracy = coverage = false = wrong = missing = conflicts = caught = (
        links
    ) = total = pair = 0
    for idx, (item, p) in enumerate(zip(batch, preds, strict=True)):
        k = item["key"]
        v = p["values"]
        answer = judge(item, v)
        success = answer == k["decision"]
        if idx % 2:
            pair += previous and success
        previous = success
        accuracy += success
        coverage += answer != "abstain"
        false += answer == "approve" and k["decision"] != "approve"
        exact += v == k["values"]
        for x, y in zip(v, k["values"]):
            wrong += x is not None and x != y
            missing += x is None and y is not None
        if k["kind"] in ("conflict", "dispute", "reverse"):
            conflicts += 1
            caught += v[k["values"].index(None)] is None
        if "fields" in k and "links" in p:
            for t, y in zip(item["terms"], k["fields"]):
                total += 1
                links += p["links"][t] == y
    return dict(
        n=len(batch),
        exact=exact,
        correct=accuracy,
        covered=coverage,
        false=false,
        wrong=wrong,
        missing=missing,
        conflict_unknown=caught,
        conflicts=conflicts,
        paired_correct=pair,
        links=links,
        total=total,
        negatives=sum(x["key"]["decision"] != "approve" for x in batch),
    )


def violations(base, new):
    reasons = [
        k
        for k in ("exact", "correct", "covered", "conflict_unknown", "paired_correct")
        if new[k] < base[k]
    ]
    reasons.extend(k for k in ("false", "wrong", "missing") if new[k] > base[k])
    return reasons


def fitness(m):
    return 4 * m["exact"] + m["correct"] + m["links"] - 8 * m["false"] - 2 * m["wrong"]


def judge(item, v):
    return decision(item["doc"], v, "threshold")


def contrasts(batch, preds):
    errors = []
    for item, p in zip(batch, preds):
        for t, j in zip(item["terms"], item["key"]["fields"]):
            other = p["links"][t]
            if j == other:
                continue
            start = item["groups"].index(t) * 4
            errors.append(
                [item["features"][start + j], item["features"][start + other]]
            )
    return errors


def evolve(train, valid, out, cycles=5, historical=False):
    if not isolated(probe=True):
        raise RuntimeError("sandbox")
    memory = out / "memory.jsonl"
    archive = (
        [json.loads(line) for line in memory.read_text().splitlines()]
        if memory.exists()
        else []
    )
    scope = digest([train, valid])
    if any(x["scope"] != scope for x in archive):
        raise ValueError("incompatible research memory")

    def record(entry):
        entry.update(scope=scope, id=digest(entry["code"]))
        with memory.open("a") as f:
            f.write(json.dumps(entry) + "\n")
        archive.append(entry)

    if not archive:
        record(
            dict(
                code=3,
                parent=None,
                cycle=0,
                status="seed",
                hypothesis="L6 similarity with joint assignment",
                train=metrics(train, predict(3, train), judge),
                validation=metrics(valid, predict(3, valid), judge),
            )
        )
    pilot = Path(__file__).parent / "archive/pilot/memory.jsonl"
    seen = [a["code"] for a in archive] + [
        json.loads(line)["code"] for line in pilot.read_text().splitlines()
    ]
    if not historical:
        seen.extend(
            json.loads(line)["code"]
            for line in (pilot.parents[1] / "main/memory.jsonl")
            .read_text()
            .splitlines()
        )
    controls = []
    for item in train[::4]:
        for t, j in zip(item["terms"], item["key"]["fields"]):
            start = item["groups"].index(t) * 4
            controls.append(
                [item["features"][start + j], item["features"][start + (j + 1) % 4]]
            )

    for cycle in range(1, cycles + 1):
        if any(a["cycle"] == cycle for a in archive):
            continue
        parent = max(
            (a for a in archive if a["status"] != "rejected"),
            key=lambda a: (fitness(a["validation"]), fitness(a["train"])),
        )
        errors = contrasts(train, predict(parent["code"], train))
        proposals = isolated(
            parent=parent["code"],
            width=len(NAMES),
            seen=seen,
            errors=errors,
            controls=controls[::4],
            historical=historical,
        )
        if not proposals:
            break
        for code, gain, expr in proposals:
            if code in seen:
                raise ValueError("duplicate")
            seen.append(code)
            train_metric = metrics(train, predict(code, train), judge)
            valid_metric = metrics(valid, predict(code, valid), judge)
            reasons = violations(parent["validation"], valid_metric)
            if fitness(train_metric) <= fitness(parent["train"]):
                reasons.append("no train gain")
            if fitness(valid_metric) <= fitness(parent["validation"]):
                reasons.append("no validation gain")
            record(
                dict(
                    code=code,
                    parent=parent["id"],
                    cycle=cycle,
                    errors=len(errors),
                    margin_gain=gain,
                    hypothesis=f"On {len(errors)} mislinked mentions, {name(expr)} favours the intended slot with mean signed preference {gain:.3f}. Test {name(code)} against its parent.",
                    train=train_metric,
                    validation=valid_metric,
                    status="rejected" if reasons else "retained",
                    reasons=reasons,
                )
            )
    best = max(
        (a for a in archive if a["status"] != "rejected"),
        key=lambda a: fitness(a["validation"]),
    )
    return dict(
        program=best["code"], id=best["id"], memory=digest(archive), scope=scope
    )


def start(root, out):
    out.mkdir(exist_ok=True)
    data = out / "development.gz"
    if not data.exists():
        e = Evidence(root)
        splits = [
            [e.prepare(d, k, []) for d, k in development(split)]
            for split in ("train", "validation")
        ]
        data.write_bytes(gzip.compress(json.dumps(splits).encode(), mtime=0))
    splits = json.loads(gzip.decompress(data.read_bytes()))
    result = evolve(*splits, out)
    path = out / "selected.json"
    if path.exists() and result != json.loads(path.read_text()):
        raise ValueError("selection changed")
    path.write_text(json.dumps(result, indent=2))
    print(result)


if __name__ == "__main__":
    start(*map(Path, sys.argv[1:]))

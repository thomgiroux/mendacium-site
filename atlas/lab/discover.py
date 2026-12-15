"""Counterexample exploration using labeled development records only."""

from itertools import combinations
from .search import predict, judge
from atlas.run import digest


def remove(item, indices):
    # Recompute competitive column features from the cached rounded similarities.
    terms = [item["terms"][i] for i in indices]
    groups = sorted(set(terms))
    rows = []
    for term in groups:
        for j in range(4):
            x = item["features"][item["groups"].index(term) * 4 + j][:]
            for col in (3, 7, 11):
                others = [
                    item["features"][item["groups"].index(t) * 4 + j][col]
                    for t in groups
                    if t != term
                ]
                x[col + 2] = round(x[col] - max(others, default=0), 5)
            x[17] = round(sum(x[i] for i in [5, 9, 13]) / 3, 5)
            rows.append(x)
    doc = item["doc"]
    lines = doc["primary"].splitlines()
    fields = [item["key"]["fields"][i] for i in indices]
    values = [v if j in fields else None for j, v in enumerate(item["key"]["values"])]
    return dict(
        doc={**doc, "primary": "\n".join(lines[i] for i in indices)},
        key=dict(values=values, fields=fields),
        features=rows,
        terms=terms,
        groups=groups,
    )


def discover(batch, program):
    # Search the full nonempty deletion lattice for each four-line control.
    variants = []
    for index, item in enumerate(batch):
        if item["key"]["kind"] != "clean":
            continue
        for size in range(1, 5):
            for keep in combinations(range(4), size):
                variants.append((index, remove(item, keep)))
    failures = {}
    for start in range(0, len(variants), 100):
        chunk = variants[start : start + 100]
        predictions = predict(program, [v for _, v in chunk])
        for (index, v), pred in zip(chunk, predictions):
            expected = judge(v, v["key"]["values"])
            observed = judge(v, pred["values"])
            if (
                observed == "approve"
                and expected != "approve"
                and index not in failures
            ):
                failures[index] = dict(
                    parent=digest(batch[index]["doc"]),
                    lines=v["doc"]["primary"].splitlines(),
                    labels=v["doc"]["labels"],
                    clauses=v["doc"]["clauses"],
                    values=v["key"]["values"],
                    predicted=pred["values"],
                    expected=expected,
                    observed=observed,
                )
    return dict(variants=len(variants), minimal=list(failures.values()))

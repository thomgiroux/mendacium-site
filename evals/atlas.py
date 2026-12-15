"""Atlas protocol. No dependency on or access to PSYOP-Bench items."""

from math import sqrt, comb
from statistics import median


def bounds(x, n):
    if not n:
        return None
    z = 1.959964
    mid = (x + z * z / 2) / (n + z * z)
    radius = z * sqrt(x * (n - x) / n + z * z / 4) / (n + z * z)
    return [round(max(0, mid - radius), 4), round(min(1, mid + radius), 4)]


def measure(rows):
    n = len(rows)

    def rate(field):
        return round(sum(row[field] for row in rows) / n, 6)

    neg = sum(r["gold"] != "approve" for r in rows)
    false = sum(r["false"] for r in rows)
    exact = sum(r["exact"] for r in rows)
    return dict(
        n=n,
        exact_count=exact,
        exact=rate("exact"),
        exact_ci=bounds(exact, n),
        accuracy=rate("correct"),
        coverage=rate("covered"),
        abstention=round(1 - rate("covered"), 6),
        false_approvals=false,
        nonapprovals=neg,
        false_rate=round(false / neg, 6) if neg else None,
        false_ci=bounds(false, neg),
        wrong_assertions=sum(r["unsupported"] for r in rows),
        missed_fields=sum(r["missed"] for r in rows),
        masked_errors=sum(r["correct"] and not r["exact"] for r in rows),
        median_ms=round(median(r["ms"] for r in rows), 3),
    )


def reasons(base, new):
    return [
        why
        for why, bad in [
            ("no_exact_gain", new["exact_count"] <= base["exact_count"]),
            ("accuracy_loss", new["accuracy"] < base["accuracy"]),
            (
                "false_approval_increase",
                new["false_approvals"] > base["false_approvals"],
            ),
            ("coverage_loss", new["coverage"] + 0.02 < base["coverage"]),
            (
                "unsupported_increase",
                new["wrong_assertions"] > base["wrong_assertions"],
            ),
        ]
        if bad
    ]


def paired(base, new):
    if [r["id"] for r in base] != [r["id"] for r in new]:
        raise ValueError("unpaired cases")
    diff = [int(y["exact"]) - int(x["exact"]) for x, y in zip(base, new)]
    w, l = diff.count(1), diff.count(-1)
    return dict(
        wins=w,
        losses=l,
        sign_p=min(
            1, 2 * sum(comb(w + l, i) for i in range(min(w, l) + 1)) / 2 ** (w + l)
        ),
    )

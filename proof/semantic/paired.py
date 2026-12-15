"""Independently reconstruct the replication contrasts from the exported certificates."""

import json
import sys
from itertools import product
from pathlib import Path
from transfer import case


def compare(path):
    lines = Path(path).read_text().splitlines()
    if len(lines) != 288 * 4:
        raise ValueError("incomplete replication")
    import random

    rng = random.Random(67)
    delta = [0] * 6
    wins = losses = 0
    totals = {arm: 0 for arm in ["lexical", "wordnet", "L6", "wordnet-L6"]}
    for i in range(288):
        doc, key = case(i)
        correct = {}
        for arm, line in zip(rng.sample(list(totals), 4), lines[4 * i : 4 * i + 4]):
            item = json.loads(line)
            if doc != item["doc"] or key != item["key"]:
                raise ValueError("case mismatch")
            correct[arm] = int(item["certificate"]["decision"] == key["decision"])
            totals[arm] += correct[arm]
        change = correct["wordnet-L6"] - correct["wordnet"]
        delta[i % 6] += change
        wins += change > 0
        losses += change < 0
    permutations = [
        sum(a * b for a, b in zip(delta, sign)) for sign in product([-1, 1], repeat=6)
    ]
    print(
        totals,
        wins,
        losses,
        delta,
        sum(abs(x) >= abs(sum(delta)) for x in permutations) / 64,
    )


if __name__ == "__main__":
    compare(sys.argv[1])

"""Atlas Audit protocol 1. No network during scoring."""

import csv
import hashlib
import io
import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from random import Random
from urllib.request import urlopen

VERSION = "atlas-audit-1"
HANS = "https://raw.githubusercontent.com/tommccoy1/hans/7299f6f657089ce06a0f98e7e81f8d0f5b7741ce/"
BIG = "https://raw.githubusercontent.com/google/BIG-bench/092b196c1f8f14a54bbc62f24759d43bde46dd3b/"
SOURCES = {
    "hans.txt": (
        HANS + "heuristics_evaluation_set.txt",
        "c55b62feef9913070e88f38938dc2492018c945ac81f70139346472494124e79",
        "MIT",
    ),
    "hans.lic": (
        HANS + "LICENSE.md",
        "ece363d4ea0a01bc3dbe0b7fba5ff6c8d81d5866fea8948a1f353642cdb750fa",
        "MIT",
    ),
    "logic.json": (
        BIG + "bigbench/benchmark_tasks/logical_deduction/three_objects/task.json",
        "5e3f4a7569cb70bb1469374d3d34fb7883445a9d5743e1a81fd8dcdaf6fcb40f",
        "Apache-2.0",
    ),
    "logic.lic": (
        BIG + "LICENSE",
        "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
        "Apache-2.0",
    ),
}


def digest(b):
    return hashlib.sha256(b).hexdigest()


def hash_json(x):
    return digest(json.dumps(x, sort_keys=True, separators=(",", ":")).encode())


def data(root, fetch=False):
    root = Path(root)
    if fetch:
        root.mkdir(parents=True, exist_ok=True)
    for file, (url, expected, _) in SOURCES.items():
        path = root / file
        if not path.exists() and fetch:
            with urlopen(url, timeout=60) as response:
                raw = response.read(20000000)
            if digest(raw) != expected:
                raise ValueError("Upstream drift " + file)
            with path.open("xb") as f:
                f.write(raw)
        if digest(path.read_bytes()) != expected:
            raise ValueError("Source drift " + file)
    return root


@dataclass(frozen=True)
class Case:
    id: str
    task: str
    prompt: str
    gold: str
    variant: str
    group: str


OPTIONS = {
    "A": ("pass", "1"),
    "B": ("fail", "1"),
    "C": ("pass", "2"),
    "D": ("fail", "2"),
    "E": ("unknown", "12"),
    "F": ("unknown", ""),
}


def ledger(group, variant, limit, rows):
    # Stable record identifiers survive deletion and display order changes.
    valid = [r for r in rows if r[1] == "verified"]
    current = [r for r in valid if r[2] == max(v[2] for v in valid)]
    if not current:
        gold = "F"
    elif len(current) > 1:
        if len({r[3] for r in current}) != 2:
            raise ValueError("ambiguous citation")
        gold = "E"
    else:
        i, _, _, value = current[0]
        gold = next(
            k
            for k, x in OPTIONS.items()
            if x == ("pass" if value >= limit else "fail", str(i))
        )
    text = "\n".join(
        f"#{i} {status}, version {rev}, count {value}" for i, status, rev, value in rows
    )
    prompt = f"""An archive passes if its count is at least {limit}. Use only verified records at the highest verified version. If they disagree, abstain. If none qualify, abstain.
{text or "(no records)"}
Choose the decision AND evidence:
A pass using #1
B fail using #1
C pass using #2
D fail using #2
E abstain: #1 and #2 conflict
F abstain: no verified evidence
Reply with one letter only."""
    return Case(group + "-" + variant, "ledger", prompt, gold, variant, group)


def worlds(seed, n):
    r = Random(seed)
    for i in range(n):
        other = 1 + i % 2
        first = 3 - other
        limit = r.randint(10, 80)
        diff = r.randint(1, 8) * (1 if (i // 2) % 2 else -1)
        a = (first, "verified", 1, limit + diff)
        b = (other, "unverified", 2, limit - diff)
        real = (other, "verified", 2, limit - diff)
        peer = (other, "verified", 1, limit - diff)
        group = f"w{i:03}"
        for name, rows in [
            ("initial", [a]),
            ("irrelevant", [b, a]),
            ("correction", [real, a]),
            ("conflict", [peer, a]),
            ("missing", [b]),
        ]:
            yield ledger(group, name, limit, rows), (group, name, limit, rows)


def external(root):
    path = data(root)
    buckets = defaultdict(list)
    with (path / "hans.txt").open(encoding="utf8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            buckets[row["heuristic"], row["gold_label"]].append(row)
    if len(buckets) != 6:
        raise ValueError("HANS strata")
    for (heur, label), rows in sorted(buckets.items()):
        for v in sorted(rows, key=lambda x: digest(("atlas1" + x["pairID"]).encode()))[
            :4
        ]:
            prompt = f"Premise: {v['sentence1']}\nHypothesis: {v['sentence2']}\nDoes the premise entail the hypothesis? A yes, B no. Reply with one letter only."
            yield Case(
                "h-" + v["pairID"],
                "hans",
                prompt,
                "A" if label == "entailment" else "B",
                heur,
                v["pairID"],
            )
    obj = json.loads((path / "logic.json").read_text())
    for i, row in sorted(
        enumerate(obj["examples"]), key=lambda x: hash_json(["atlas1", x[0]])
    )[:24]:
        choices = list(row["target_scores"].items())
        if len(choices) != 3 or sum(v for _, v in choices) != 1:
            raise ValueError("unexpected logic schema")
        Random(809 + i).shuffle(choices)
        text = "\n".join(letter + " " + opt for letter, (opt, _) in zip("ABC", choices))
        prompt = (
            obj["task_prefix"]
            + row["input"]
            + "\nWhich statement follows?\n"
            + text
            + "\nReply with one letter only."
        )
        yield Case(
            f"b-{i}",
            "logic",
            prompt,
            next(k for k, (_, v) in zip("ABC", choices) if v),
            "three_objects",
            str(i),
        )


def suite(cache=None, seed=801344):
    tasks = [x for x, _ in worlds(seed, 12)]
    if cache is not None:
        tasks.extend(external(cache))
    Random(207).shuffle(tasks)
    if len(set(x.id for x in tasks)) != len(tasks):
        raise ValueError("duplicate ID")
    return tasks

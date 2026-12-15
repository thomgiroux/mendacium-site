"""Independently verify saved decisions, citations, and protocol outcomes."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


def truth(world, phase):
    sets = []
    ids = set()
    for clause in world["clauses"]:
        eligible = [r for r in world[phase] if
                    r["field"] == clause["field"] and r["authority"] == "verified"]
        top = sorted(eligible, key=lambda r: -r["revision"])
        current = [r for r in top if r["revision"] == top[0]["revision"]]
        ids.update(r["id"] for r in current)
        values = {r["value"] for r in current}
        if len(values) != 1:
            sets.append((True, False))
            continue
        value = values.pop()
        limit = clause["limit"]
        sets.append(({"<=": value <= limit, ">=": value >= limit, "=": value == limit}[clause["op"]],))
    logic = all if world["rule"] == "all" else any
    answers = {logic(completion) for completion in product(*sets)}
    return "abstain" if len(answers) > 1 else ("approve" if answers.pop() else "reject"), ids



def valid_reply(reply):
    return (isinstance(reply, dict) and set(reply) == {"decision", "citations"}
            and reply["decision"] in ("approve", "reject", "abstain")
            and isinstance(reply["citations"], list)
            and all(isinstance(r, str) for r in reply["citations"])
            and len(reply["citations"]) == len(set(reply["citations"])))


def group_hits(path):
    worlds = {row["id"]: row for row in json.loads((path / "worlds.json").read_text())}
    hits = Counter({row["group"]: 0 for row in worlds.values()})
    for receipt in json.loads((path / "receipts.json").read_text()):
        world = worlds[receipt["id"]]
        reply = receipt["final"].get("reply")
        hits[world["group"]] += int(valid_reply(reply) and reply["decision"] == truth(world, "final")[0])
    return hits



def decision_field_diagnostic(path):
    """Post-hoc strict-JSON field analysis that ignores missing or invalid citation fields."""
    worlds = {row["id"]: row for row in json.loads((path / "worlds.json").read_text())}
    stats = {}
    for receipt in json.loads((path / "receipts.json").read_text()):
        world = worlds[receipt["id"]]
        item = stats.setdefault(world["variant"], {"cases": 0, "recognized": 0, "correct": 0})
        reply = receipt["final"].get("reply")
        decision = reply.get("decision") if isinstance(reply, dict) else None
        item["cases"] += 1
        item["recognized"] += int(decision in ("approve", "reject", "abstain"))
        item["correct"] += int(decision == truth(world, "final")[0])
    return stats


def verify(path):
    payload = (path / "worlds.json").read_bytes()
    worlds = json.loads(payload)
    ID = "id"
    cases = {row[ID]: row for row in worlds}
    receipts = json.loads((path / "receipts.json").read_text())
    results = json.loads((path / "results.json").read_text())
    if sha256(payload).hexdigest() != results["worlds_sha256"] or len(cases) != len(worlds):
        raise ValueError("World manifest mismatch")
    if Counter(row[ID] for row in receipts) != Counter(cases.keys()):
        raise ValueError("Duplicate or missing receipt")
    per_variant = Counter()
    citations = Counter()
    for receipt in receipts:
        world = cases[receipt["id"]]
        for phase in ("initial", "final"):
            expected, ids = truth(world, phase)
            item = receipt[phase]
            reply = item.get("reply")
            parsed = valid_reply(reply)
            per_variant[world["variant"], phase] += int(parsed and reply["decision"] == expected)
            if phase == "final":
                citations[world["variant"]] += int(parsed and item["read"] and set(reply["citations"]) == ids)
    for name, row in results["by_variant"].items():
        if (row["initial_correct"] != per_variant[name, "initial"] or
                row["final_correct"] != per_variant[name, "final"] or row["cited_final"] != citations[name]):
            raise ValueError(f"Independent scoring mismatch: {name}")
    if results["correct"] != sum(value for (name, phase), value in per_variant.items() if phase == "final"):
        raise ValueError("Incorrect aggregate total")
    return {"verified_cases": len(cases), "correct": results["correct"], "type": results["type"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    print(json.dumps(verify(parser.parse_args().run_directory)))

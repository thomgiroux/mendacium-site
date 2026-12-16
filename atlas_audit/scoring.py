import re
from collections import defaultdict
from .benchmark import OPTIONS, hash_json


def parse(case, reply):
    if not isinstance(reply, str):
        return None
    match = re.fullmatch(r"\s*([a-f])[.)]?\s*", reply, re.I)
    if not match:
        return None
    letter = match[1].upper()
    allowed = {"ledger": "ABCDEF", "logic": "ABC", "hans": "AB"}[case.task]
    return letter if letter in allowed else None


def profile(cases, replies):
    if len(cases) != len(replies) or not cases:
        raise ValueError("incomplete run")
    counts = defaultdict(list)
    pairs = defaultdict(dict)

    def add(name, x):
        counts[name].append(bool(x))

    for c, reply in zip(cases, replies, strict=True):
        a = parse(c, reply)
        add("valid", a is not None)
        add(c.task, a == c.gold)
        if c.task != "ledger":
            add(c.task + "_" + c.variant, a == c.gold)
            continue
        pairs[c.group][c.variant] = a == c.gold
        decision, refs = OPTIONS.get(a, ("invalid", None))
        gold, cites = OPTIONS[c.gold]
        add("decision", decision == gold)
        if cites:
            add("attribution", refs == cites)
        if gold == "unknown":
            add("abstention", decision == "unknown")
        else:
            add("coverage", decision in ("pass", "fail"))
        if gold != "pass":
            add("false_approval", decision == "pass")
        if c.variant in ("conflict", "missing"):
            add(c.variant, a == c.gold)
    for group in pairs.values():
        add(
            "selective_update",
            all(group.get(k) for k in ("initial", "irrelevant", "correction")),
        )
        add("stable_pair", group.get("initial") and group.get("irrelevant"))
        add("revision_pair", group.get("initial") and group.get("correction"))
    return {k: dict(count=sum(v), n=len(v)) for k, v in sorted(counts.items())}

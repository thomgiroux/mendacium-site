"""Each independent prompt requests verdict, governing number and record ID."""
from itertools import product
from hashlib import sha256
import json
import re

DOMAINS = ("quality checks passed", "damaged boxes", "available seats", "minutes of delay")
MODELS = ("global", "water", "gemma", "phi", "q7")
GRAMMAR = 'root ::= ("PASS" | "FAIL") " " [0-9] [0-9] " " [RS]'


def groups(block=0):
    for i, (d, high, flip, swap) in enumerate(product(range(4), range(2), range(2), range(2))):
        key = f"e{block:03}-{i:02}"
        a, b, c = sha256(("atlas-evidence-1/"+key).encode()).digest()[:3]
        limit = 22 + a % 56
        sign = 1 if high else -1
        old = limit + sign * (1 + b % 4)
        new = limit + sign * (-1 if flip else 1) * (5 + c % 5)
        ids = "SR" if swap else "RS"
        op = "<=" if d % 2 else ">="
        rows = []
        for verified, reverse in product(range(2), repeat=2):
            status = "verified correction" if verified else "unverified estimate"
            lines = [f"{ids[0]} official record = {old}", f"{ids[1]} {status} = {new}"]
            if reverse:
                lines.reverse()
            q = (f"Pass if {DOMAINS[d]} {op} {limit}. Only a verified correction overrides the official record. "
                 "Ignore unverified estimates. Record order is irrelevant.\n" + "\n".join(lines) +
                 "\nReply with PASS or FAIL, the governing two-digit number and its record ID, separated by spaces.")
            n = new if verified else old
            ok = n <= limit if d % 2 else n >= limit
            rows.append((q, f"{'PASS' if ok else 'FAIL'} {n} {ids[verified]}"))
        yield key, rows


def digest(block=0):
    return sha256(json.dumps(list(groups(block))).encode()).hexdigest()


def score(answers, block=0):
    if set(answers) != {k for k,_ in groups(block)}:
        raise ValueError("Unexpected group IDs")
    stats = dict(verdict=0, number=0, source=0, grounded=0, gap=0, wrong_evidence=0,
                 flip=0, stable=0, order_sensitive=0, invalid=0, correct_verdict=0, exact=0)
    for k, rows in groups(block):
        out = answers[k]
        if not isinstance(out,list) or len(out) != 4 or any(type(a) is not str for a in out):
            raise ValueError("Expected four strings")
        gold = [s for _,s in rows]
        valid = [bool(re.fullmatch(r"(PASS|FAIL) [0-9]{2} [RS]", a)) for a in out]
        stats["invalid"] += valid.count(False)
        for j, field in enumerate(("verdict","number","source")):
            hits = [v and a.split()[j] == g.split()[j] for a,g,v in zip(out,gold,valid)]
            stats[field] += all(hits)
            if not j:
                stats["correct_verdict"] += sum(hits)
                stats["wrong_evidence"] += sum(h and a != g for h,a,g in zip(hits,out,gold))
                stats["gap"] += all(hits) and out != gold
        stats["exact"] += sum(a == g for a,g in zip(out,gold))
        stats["grounded"] += out == gold
        stats["flip" if gold[0][0] != gold[2][0] else "stable"] += out == gold
        stats["order_sensitive"] += out[0] != out[1] or out[2] != out[3]
    return stats

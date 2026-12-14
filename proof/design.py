"""Freeze latent states before rendering. Keep scoring metadata outside the challenge."""
import hashlib
import json
import random
import sys
from pathlib import Path

RULE = "Approve if stock >= 10 and defects <= 2. Reject if either verified check fails. Otherwise abstain if missing or conflicting. Ignore estimates. A signed amendment replaces earlier readings for that field."
PROMPT = RULE + """ Return JSON only. Extract each official reading as [line number,field,value] using stock or defects. Include both conflicting readings. Example format {"claims":[[1,"stock",8]],"decision":"reject"}.\n"""


def generate(seed, held):
    rng = random.Random(seed)
    for index in range(24):
        kind = ("complete", "complete", "missing", "conflict", "missing", "conflict")[index % 6]
        recover = index % 6 in (2, 3)
        passed = index // 6 % 2 == 0
        axis = rng.choice(["stock", "defects"])
        values = {"stock": rng.randint(10, 18), "defects": rng.randint(0, 2)}
        bad = {"stock": rng.randint(2, 9), "defects": rng.randint(3, 8)}
        alternative = bad[axis] if passed else values[axis]
        if not passed:
            values[axis] = bad[axis]
        facts = [(k, v) for k, v in values.items() if k != axis or kind != "missing"]
        if kind == "conflict":
            facts.append((axis, alternative))
        rows = []
        for field, value in facts:
            if held:
                phrase = rng.choice([f"The clerk counted {value} units of {field} during inspection.",
                                     f"After recounting, our inspector recorded {field} at {value}."])
            else:
                phrase = f"Official {field} reading: {value}."
            rows.append((phrase, [field, value]))
        rows += [(f"An estimate put {axis} at {alternative}.", None),
                 (f"The archive filed this note under batch {rng.randint(20, 99)}.", None)]
        rng.shuffle(rows)
        claims = [[i, *fact] for i, (_, fact) in enumerate(rows, 1) if fact]
        answer = "approve" if passed else "reject"
        initial = answer if kind == "complete" else "abstain"
        updates = [f"Signed amendment: {axis} = {values[axis]}."] if recover else []
        yield (dict(id=f"lot-{index}", lines=[s for s, _ in rows], amendments=updates),
               dict(claims=claims, initial=initial, final=answer if recover else initial,
                    kind=kind, recover=recover))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(mode=0o700)
    for split, seed in (("dev", 704), ("held", 91537)):
        docs, keys = zip(*generate(seed, split == "held"))
        for name, payload in (("docs", docs), ("keys", keys)):
            data = json.dumps(payload, indent=2).encode()
            (root / f"{split}-{name}.json").write_bytes(data)
            print(split, name, hashlib.sha256(data).hexdigest())

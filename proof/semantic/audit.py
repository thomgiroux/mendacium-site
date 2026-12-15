"""Rebuild the authorized inputs, independently score, and optionally repeat every link."""

import json
import subprocess
import sys
from pathlib import Path
from engine import digest, extract
from experiment import report
from models import MODELS, Encoder
from worlds import DOMAINS, SHIFTS, render


def require(ok):
    if not ok:
        raise ValueError("trace mismatch")


def audit(path, root=None):
    result = json.loads((path / "semantic.json").read_text())
    rows = [
        json.loads(line) for line in (path / "traces.jsonl").read_text().splitlines()
    ]
    require(result["split"] == "test")
    require(
        result["trace_digest"]
        == digest([{k: v for k, v in r.items() if k != "ms"} for r in rows])
    )
    require(report(rows) == result["systems"])
    aliases = {k: [v] for names, seen, _ in DOMAINS for k, v in zip(names, seen)}
    arms = {"lexical": (None, False)}
    for name in MODELS:
        enc = Encoder(root, name) if root else None
        arms[name] = (enc, False)
        arms["hybrid-" + name] = (enc, True)
    expected = {(i, s, a) for i in range(240) for s in SHIFTS for a in arms}
    stream = []
    for r in rows:
        i, s, a = r["i"], r["shift"], r["arm"]
        expected.remove((i, s, a))
        doc, key = render(i, s)
        c = r["certificate"]
        require(
            r["gold"] == key["decision"]
            and r["kind"] == key["kind"]
            and r["decision"] == c["decision"]
        )
        require(
            r["correct"] == (c["decision"] == key["decision"])
            and r["exact"] == (c["values"] == key["values"])
        )
        require(r["opened"] == (c["opened"] is not None))
        passes = [
            None
            if x is None
            else x >= p["limit"]
            if p["op"] == ">="
            else x <= p["limit"]
            for p, x in zip(doc["clauses"], c["before"])
        ]
        prior = (
            "approve"
            if passes.count(True) >= doc["k"]
            else "reject"
            if passes.count(False) > 3 - doc["k"]
            else "abstain"
        )
        require(r["before"] == (prior == r["gold"]))
        if root:
            require(extract(doc, aliases, *arms[a]) == c)
        stream.append(json.dumps(dict(doc=doc, certificate=c, key=key)))
    require(not expected)
    subprocess.run(
        ["node", str(Path(__file__).with_name("replay.mjs"))],
        input="\n".join(stream),
        text=True,
        check=True,
    )
    print("Recomputed field links:", bool(root))


if __name__ == "__main__":
    audit(Path(sys.argv[1]), *sys.argv[2:])

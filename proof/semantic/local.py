"""Local synthetic-document SDK. Reproduce field hypotheses and surface disagreement."""

import json
import sys
from pathlib import Path
from engine import extract
from models import Encoder


def review(doc, root):
    if (
        len(doc["labels"]) != 3
        or len(doc["clauses"]) != 3
        or doc["k"] not in (1, 2, 3)
        or any(
            c["field"] != f"f{i}"
            or c["op"] not in ("<=", ">=")
            or type(c["limit"]) is not int
            for i, c in enumerate(doc["clauses"])
        )
    ):
        raise ValueError("expected three ordered integer threshold clauses")
    results = {
        name: extract(doc, {}, Encoder(root, name), True)
        for name in ("all-MiniLM-L6-v2", "paraphrase-MiniLM-L3-v2")
    }
    a, b = results.values()

    def links(c):
        return [(s["source"], s["start"], s["field"]) for s in c["claims"]]

    return {
        "doc": doc,
        "hypotheses": results,
        "same_links": links(a) == links(b),
        "semantics": "unproven",
        "mode": "local_synthetic_research",
    }


if __name__ == "__main__":
    doc = json.loads(Path(sys.argv[2]).read_text())
    if len(sys.argv) == 4:
        expected = json.loads(Path(sys.argv[3]).read_text())
        if review(doc, sys.argv[1]) != expected:
            raise SystemExit("semantic replay mismatch")
        print("Reproduced both hypotheses")
    else:
        print(json.dumps(review(doc, sys.argv[1]), indent=2, ensure_ascii=False))

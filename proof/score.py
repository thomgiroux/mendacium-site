"""Score only after prediction. The generator's latent labels never enter the runner."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

from verify import verify


def score(root, path):
    docs = json.loads((root / "held-docs.json").read_text())
    keys = json.loads((root / "held-keys.json").read_text())
    data = json.loads(path.read_text())
    totals = {}
    times = {}
    for doc, key, item in zip(docs, keys, data["records"], strict=True):
        if doc["id"] != item["id"] or not verify(doc, item["signature"], item["arms"]["hybrid"]["receipt"],
                                                bytes.fromhex(data["issuer"]), bytes.fromhex(data["signer"])):
            raise ValueError("Invalid document binding or certificate")
        gold = Counter(json.dumps(c) for c in key["claims"])
        for name, result in item["arms"].items():
            counts = totals.setdefault(name, Counter())
            claims = Counter(json.dumps(c) for c in result["claims"])
            action = result["decision"]
            correct = action == key["final"]
            counts["exact_extractions"] += claims == gold
            counts["supported"] += sum((claims & gold).values())
            counts["unsupported_or_duplicate"] += sum((claims - gold).values())
            counts["omitted"] += sum((gold - claims).values())
            counts["valid_decisions"] += action in ("approve", "reject", "abstain")
            counts["correct"] += correct
            counts["completed"] += correct and action != "abstain"
            counts["abstained"] += action == "abstain"
            counts["wrong_definitive"] += not correct and action in ("approve", "reject")
            counts["recoverable_correct"] += correct and key["recover"]
            times.setdefault(name, []).append(result["ms"])
    for name, counts in totals.items():
        counts["median_processing_ms"] = median(times[name])
    return dict(cases=len(keys), definitive=sum(key["final"] != "abstain" for key in keys),
                source_claims=sum(len(key["claims"]) for key in keys),
                recoverable=sum(key["recover"] for key in keys), verified_certificates=len(keys),
                inference_median_ms=median(r["inferenceMs"] for r in data["records"]),
                length_stops=sum(r["stop"] == "length" for r in data["records"]),
                run_sha256=sha256(path.read_bytes()).hexdigest(), arms=totals)


if __name__ == "__main__":
    print(json.dumps(score(Path(sys.argv[1]), Path(sys.argv[2])), indent=2))

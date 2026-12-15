"""Recheck private runs and emit aggregate results for the public lab."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from score import score

root = Path(sys.argv[1])
frozen = root / "frozen"
cohorts = []
for label, source, name, revision, digest in [
    ("Qwen2.5 0.5B", "qwen05", "05", "41ba88dbac95fed2528c92514c131d73eb5a174b",
     "6eb923e7d26e9cea28811e1a8e852009b21242fb157b26149d3b188f3a8c8653"),
    ("Qwen2.5 1.5B", "qwen15", "15", "9eadc66189c7641e1ddd226b8267a9119b2ce2d4",
     "1adf0b11065d8ad2e8123ea110d1ec956dab4ab038eab665614adba04b6c3370"),
    ("Qwen2.5 0.5B schema follow-up", "schema", "schema", "41ba88dbac95fed2528c92514c131d73eb5a174b",
     "6eb923e7d26e9cea28811e1a8e852009b21242fb157b26149d3b188f3a8c8653"),
]:
    report = score(frozen, root / f"{name}-run.json")
    cohorts.append(dict(name=label, model_revision=revision, weight_sha256=digest,
                        responses_sha256=sha256((root / f"{source}.jsonl").read_bytes()).hexdigest(), **report))
print(json.dumps(dict(version="0.1", runtime="llama.cpp b7012 CPU Q4_K_M",
                      temperature=0, max_tokens=100, seed=42, runs=cohorts,
                      design={p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(frozen.glob("*.json"))}),
                 indent=2))

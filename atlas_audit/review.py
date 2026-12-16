"""Regenerate inputs, check integrity and produce local human-readable evidence."""

import json, math
from pathlib import Path
from .benchmark import hash_json, VERSION, suite, SOURCES
from .runner import summarize
from .adapters import SETTINGS

NAMES = {
    "ledger": "Decision and citation",
    "decision": "Decision",
    "attribution": "Evidence attribution",
    "conflict": "Conflicting evidence",
    "missing": "Missing evidence",
    "hans": "HANS entailment",
    "logic": "BIG-bench deduction",
    "selective_update": "Selective update",
    "stable_pair": "Ignore unverified",
    "revision_pair": "Follow verified revision",
    "abstention": "Required abstention",
    "coverage": "Decidable coverage",
    "false_approval": "False approval (lower is better)",
    "valid": "Format validity",
}


def require(test, message):
    if not test:
        raise ValueError(message)


def verify(directory, cache=None):
    out = Path(directory)
    manifest = json.loads((out / "manifest.json").read_text())
    require(
        manifest["protocol"] == VERSION and type(manifest["seed"]) is int,
        "protocol mismatch",
    )
    require(manifest["model"] and manifest["revision"], "model identity missing")
    if manifest["backend"] in ("llama.cpp", "openai-compatible"):
        require(manifest["generation"] == SETTINGS, "generation drift")
    if manifest["sources"]:
        require(
            cache and manifest["sources"] == json.loads(json.dumps(SOURCES)),
            "pinned cache required",
        )
    cases = suite(cache if manifest["sources"] else None, manifest["seed"])
    traces = [
        json.loads(line) for line in (out / "trace.jsonl").read_text().splitlines()
    ]
    for c, r in zip(cases, traces, strict=True):
        require(
            r["id"] == c.id and r["prompt_hash"] == hash_json(c.prompt), "case mismatch"
        )
        require(
            type(r["reply"]) is str
            and len(r["reply"]) <= 4096
            and type(r["ms"]) in (int, float)
            and math.isfinite(r["ms"])
            and r["ms"] >= 0,
            "malformed trace",
        )
    result = summarize(manifest, cases, traces)
    require(
        hash_json(result) == hash_json(json.loads((out / "profile.json").read_text())),
        "profile mismatch",
    )
    return manifest, result


def interval(x, n):
    z = 1.959964
    mid = (x + z * z / 2) / (n + z * z)
    half = z * math.sqrt(x * (n - x) / n + z * z / 4) / (n + z * z)
    return f"{max(0, mid - half):.1%}–{min(1, mid + half):.1%}"


def markdown(m, p):
    # Render model-supplied metadata as a code block. Replies stay in the private trace.
    lines = [
        "# Atlas reliability profile",
        "",
        "    " + json.dumps(m, sort_keys=True),
        "",
        f"Run digest `{p['run_hash']}` · {p['total_ms'] / 1000:.2f} s of model calls",
        "",
        "|Measure|Count|Rate|Wilson 95%|",
        "|---|---:|---:|---:|",
    ]
    for key, label in NAMES.items():
        if key in p["metrics"]:
            v = p["metrics"][key]
            x, n = v["count"], v["n"]
            lines.append(f"|{label}|{x}/{n}|{x / n:.1%}|{interval(x, n)}|")
    lines.extend(
        [
            "",
            "Intervals are descriptive. Presentations within a world share evidence. Format failures count as errors and never as abstentions. Read false approvals alongside coverage and validity.",
            "",
            "## Failures",
            "",
        ]
    )
    lines.extend(f"- {row['id']} · {row['category']}" for row in p["failures"])
    return "\n".join(lines) + "\n"

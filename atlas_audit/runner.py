import json, time, platform
from pathlib import Path
from .adapters import SETTINGS
from .benchmark import suite, hash_json, VERSION, SOURCES
from .scoring import profile, parse


def audit(
    ask,
    *,
    model,
    revision,
    output,
    cache=None,
    seed=801344,
    backend="callable",
    metadata=None,
):
    """ask(prompt: str) -> str. The caller controls the model and all external access."""
    cases = suite(cache, seed)
    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)
    manifest = dict(
        protocol=VERSION,
        model=model,
        revision=revision,
        backend=backend,
        seed=seed,
        python=platform.python_version(),
        generation=SETTINGS if backend in ("llama.cpp", "openai-compatible") else None,
        sources=SOURCES if cache else {},
        metadata=metadata or {},
    )
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
    traces = []
    with (out / "trace.jsonl").open("x") as f:
        for c in cases:
            t = time.perf_counter_ns()
            reply = ask(c.prompt)
            ms = (time.perf_counter_ns() - t) / 1e6
            if not isinstance(reply, str) or len(reply) > 4096:
                raise ValueError("invalid adapter result")
            row = dict(id=c.id, prompt_hash=hash_json(c.prompt), reply=reply, ms=ms)
            f.write(json.dumps(row) + "\n")
            f.flush()
            traces.append(row)
    report = summarize(manifest, cases, traces)
    (out / "profile.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def summarize(manifest, cases, traces):
    replies = [r["reply"] for r in traces]
    failures = [
        dict(id=c.id, category="invalid" if not parse(c, r) else "incorrect")
        for c, r in zip(cases, replies)
        if parse(c, r) != c.gold
    ]
    return dict(
        run_hash=hash_json([manifest, traces]),
        metrics=profile(cases, replies),
        total_ms=round(sum(x["ms"] for x in traces), 2),
        failures=failures,
    )

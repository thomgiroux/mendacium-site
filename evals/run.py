"""Run Mendacium Eval locally, or explicitly opt in to a metered Inspect provider."""
import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
import math
import os
import re
from pathlib import Path
import platform
from time import perf_counter
from urllib.parse import urlsplit

from inspect_ai import eval as inspect_eval
from inspect_ai.model import GenerateConfig, get_model

from .track_a import ITEM_SHA256, RELEASE, REVISION, track_a


def route(model, base_url, allow_metered, max_cost):
    if model.startswith("openai-api/local/") and base_url:
        parsed = urlsplit(base_url)
        if (parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "::1", "localhost"}
                or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path != "/v1"):
            raise ValueError("Local endpoints must be explicit loopback HTTP URLs ending in /v1.")
        return "local_loopback", "local"
    if model.startswith("hf/") and not base_url:
        return "local_huggingface", None
    if not allow_metered or max_cost is None or not math.isfinite(max_cost) or max_cost <= 0:
        raise ValueError("Remote providers require --allow-metered and a positive --max-cost-usd.")
    if base_url:
        parsed = urlsplit(base_url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("Remote base URLs must be HTTPS and contain no credentials, query or fragment.")
    return "remote_opt_in", None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Inspect provider/model identifier")
    parser.add_argument("--model-revision", required=True, help="Exact artifact revision or provider snapshot identifier")
    parser.add_argument("--runtime", required=True, help="Serving runtime and version")
    parser.add_argument("--weights-sha256", help="Digest of local model weights, when available")
    parser.add_argument("--base-url")
    parser.add_argument("--out", required=True, type=Path, help="New private directory for Inspect logs and reports")
    parser.add_argument("--limit", type=int, choices=range(1, 33), metavar="1..32", help="Smoke subset, ineligible for the leaderboard")
    parser.add_argument("--max-connections", type=int, choices=range(1, 17), default=2)
    parser.add_argument("--allow-metered", action="store_true")
    parser.add_argument("--max-cost-usd", type=float, help="Inspect estimated ceiling for configured prices")
    args = parser.parse_args()
    try:
        mode, key = route(args.model, args.base_url, args.allow_metered, args.max_cost_usd)
    except ValueError as error:
        parser.error(str(error))
    if args.weights_sha256 and (
        len(args.weights_sha256) != 64 or any(char not in "abcdef0123456789" for char in args.weights_sha256)
    ):
        parser.error("--weights-sha256 must be a lowercase SHA-256 digest.")
    os.umask(0o077)
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)

    config = GenerateConfig(temperature=0, max_tokens=2000, max_connections=args.max_connections,
                            max_retries=0, timeout=180)
    model_args = {}
    if mode == "local_huggingface":
        if not re.fullmatch(r"[0-9a-f]{40}", args.model_revision):
            parser.error("Native Hugging Face inference requires a pinned 40-character revision.")
        from huggingface_hub import snapshot_download
        snapshot = snapshot_download(
            args.model.removeprefix("hf/"), revision=args.model_revision,
            allow_patterns=["*.safetensors", "*.json", "*.model", "*.txt", "*.jinja", "*.tiktoken"],
        )
        model_args = {"model_path": snapshot, "trust_remote_code": False, "do_sample": False,
                      "use_safetensors": True}
    model = get_model(args.model, base_url=args.base_url, api_key=key, config=config, **model_args)
    started = datetime.now(timezone.utc)
    start = perf_counter()
    manifest = {
        "framework": "Mendacium Eval v0.1", "methodology": RELEASE, "split": "public_pilot",
        "benchmark_revision": REVISION, "items_sha256": ITEM_SHA256, "model": args.model,
        "model_revision": args.model_revision, "weights_sha256": args.weights_sha256, "runtime": args.runtime,
        "provider_mode": mode, "python": platform.python_version(), "platform": platform.platform(),
        "inspect_ai": importlib.metadata.version("inspect-ai"),
        "generation": config.model_dump(exclude_none=True), "limit": args.limit,
        "started_at": started.isoformat(),
    }
    manifest_path = args.out / "run.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    logs = []
    try:
        logs = inspect_eval(track_a(), model=model, limit=args.limit, log_dir=str(args.out / "logs"),
                            log_samples=True, log_model_api=False, display="plain", sample_shuffle=False,
                            ctl_server=False, fail_on_error=False,
                            cost_limit=args.max_cost_usd if mode == "remote_opt_in" else None)
    finally:
        manifest.update(
            finished_at=datetime.now(timezone.utc).isoformat(),
            wall_seconds=round(perf_counter() - start, 3),
            inspect_log=Path(logs[0].location).name if logs and logs[0].location else None,
        )
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    if not logs:
        raise SystemExit("Inspect did not return a run.")
    from .report import write_report
    report = write_report(args.out)
    if report["execution"]["inspect_status"] != "success" or not report["execution"]["complete_items"]:
        raise SystemExit("Inspect did not finish successfully. See the private log and aggregate report.")
    if args.limit is None and not report["eligible_for_pilot_leaderboard"]:
        raise SystemExit("The full pilot did not meet completion requirements. An aggregate diagnostic report was saved.")


if __name__ == "__main__":
    main()

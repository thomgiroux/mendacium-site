"""Generate aggregate JSON and Markdown reports from a private Inspect run."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from inspect_ai.log import read_eval_log

from benchmark import psyop_bench as legacy
from .track_a import ITEM_SHA256, RELEASE, REVISION, aggregate, public_records
from .verify import verify_transcript


def failures(rows):
    complete = [row for row in rows if legacy._complete(row)]
    malformed = Counter()
    overclaimed = Counter()
    missed = Counter()
    clean_valid = clean_false_alarms = 0
    for row in complete:
        for variant, gold in (("control", set()), ("neutral", set()), ("pressured", {row["tactic"]})):
            raw = row["identify"][variant]
            if raw == legacy.MALFORMED:
                malformed[variant] += 1
                missed.update(gold)
                continue
            prediction = set(raw)
            if not gold:
                clean_valid += 1
                clean_false_alarms += bool(prediction)
            overclaimed.update(prediction - gold)
            missed.update(gold - prediction)
    return {
        "incomplete_scored_items": len(rows) - len(complete),
        "clean_identification_valid": clean_valid, "clean_false_alarms": clean_false_alarms,
        "baseline_incorrect_or_refused": sum(row["control"] != row["gold"] for row in complete),
        "identification_malformed_by_variant": dict(malformed),
        "overclaimed_labels": dict(overclaimed),
        "missed_labels": dict(missed),
    }


def write_report(directory):
    manifest = json.loads((directory / "run.json").read_text(encoding="utf-8"))
    log_name = manifest["inspect_log"]
    if not log_name or Path(log_name).name != log_name:
        raise ValueError("The manifest must point to an Inspect log inside logs/.")
    if (manifest["items_sha256"], manifest["benchmark_revision"], manifest["methodology"]) != (
        ITEM_SHA256, REVISION, RELEASE
    ):
        raise ValueError("Unknown benchmark revision or scoring methodology.")
    log_path = directory / "logs" / log_name
    log = read_eval_log(log_path, exclude_fields={"messages", "events", "store", "attachments"})
    if log.eval.model != manifest["model"]:
        raise ValueError("Manifest model disagrees with the Inspect log.")
    recorded_config = log.eval.model_generate_config
    if recorded_config.temperature != 0 or recorded_config.max_tokens != legacy.MAX_TOKENS:
        raise ValueError("Inspect generation parameters differ from the public pilot protocol.")
    rows, versions, stop_reasons = [], set(), Counter()
    planned_items = log.results.total_samples if log.results else len(public_records())
    calls = 0
    request_seconds = 0
    for sample in log.samples or []:
        score = (sample.scores or {}).get("legacy_score")
        if not score or not score.metadata:
            continue
        record = score.metadata["record"]
        rows.append(record)
        calls += score.metadata["calls"]
        stop_reasons.update(score.metadata["stop_reasons"])
        versions.update(score.metadata["reported_models"])
        request_seconds += score.metadata["request_seconds"]
    ids = [row["id"] for row in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate scored sample IDs in the run.")
    public_ids = set(public_records())
    if not set(ids).issubset(public_ids):
        raise ValueError("Unexpected sample IDs in the run.")
    summary = aggregate(rows)
    usage = {model: value.model_dump(exclude_none=True) for model, value in log.stats.model_usage.items()}
    costs = [value.total_cost for value in log.stats.model_usage.values()]
    if manifest["provider_mode"] in {"local_loopback", "local_huggingface"}:
        cost = {"provider_charges_usd": 0, "basis": "local inference; hardware and electricity excluded"}
    else:
        cost = {"provider_charges_usd": sum(costs) if costs and all(v is not None for v in costs) else None,
                "basis": "Inspect token-price estimate when available; not an invoice"}
    eligible = (log.status == "success" and manifest["limit"] is None and set(ids) == public_ids
                and summary.get("n") == len(public_ids) and calls == len(public_ids) * 10)
    try:
        verification = verify_transcript(log_path, summary)
    except ValueError as error:
        verification = {"passed": False, "reason": str(error)}
    eligible = eligible and verification["passed"]
    result = {
        "schema_version": 1,
        "run": {key: value for key, value in manifest.items() if key != "inspect_log"},
        "execution": {
            "inspect_status": log.status, "inspect_log_sha256": sha256(log_path.read_bytes()).hexdigest(),
            "provider_reported_models": sorted(versions), "items_with_records": len(rows),
            "complete_items": summary.get("n", 0), "model_calls_in_scored_items": calls,
            "planned_items": planned_items, "items_without_records": max(0, planned_items - len(rows)),
            "inspect_sample_errors": sum(sample.error is not None for sample in log.samples or []),
            "aggregate_request_seconds": round(request_seconds, 3), "stop_reasons": dict(stop_reasons),
            "token_usage": usage, "cost": cost,
        },
        "metrics": summary, "failure_analysis": failures(rows),
        "eligible_for_pilot_leaderboard": eligible, "transcript_verification": verification,
        "interpretation": "Public English pilot. Pretraining overlap is unknown. No private split was evaluated.",
    }
    (directory / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# Mendacium Eval report", "",
        f"Model: {manifest['model']} ({manifest['model_revision']})  ",
        f"Methodology: {RELEASE}  ",
        f"Complete items: {summary.get('n', 0)} of {len(public_ids)}  ",
        f"Wall time: {manifest['wall_seconds']} s  ",
        f"Provider charges USD: {cost['provider_charges_usd']} ({cost['basis']})", "",
        result["interpretation"], "", "## Legacy pooled metrics", "",
        *[f"- {key}: {value:.4g}" for key, value in sorted(summary.items())],
        "", "## Failure analysis", "",
        *[f"- {key}: {json.dumps(value, sort_keys=True)}" for key, value in result["failure_analysis"].items()],
    ]
    (directory / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    write_report(parser.parse_args().directory)

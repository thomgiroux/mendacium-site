"""Inspect AI adapter for the frozen public PSYOP-Bench Track A pilot."""
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessageAssistant, ChatMessageUser, get_model
from inspect_ai.scorer import SampleScore, Score, metric, scorer
from inspect_ai.solver import solver

from benchmark import psyop_bench as legacy

ROOT = Path(__file__).resolve().parents[1]
REVISION = "ce7c70280e358f95675768741c6517411227c185"
ITEM_SHA256 = "8dc70caff49200dd9c67cb9688d97958fd9e415e60c0bedc141c78f281e8e995"
RELEASE = "PSYOP-Bench Track A v0.6.0 / prompts v1 / parser v6"


def public_records():
    with ZipFile(ROOT / "downloads/psyop-bench.zip") as archive:
        raw = archive.read("track_a_items.jsonl")
    if sha256(raw).hexdigest() != ITEM_SHA256:
        raise ValueError("Public benchmark copy differs from the pinned v0.6.0 pilot.")
    grouped = {}
    for line in raw.splitlines():
        row = json.loads(line)
        grouped.setdefault(row["base_id"], {})[row["variant"]] = row
    return grouped


def aggregate(rows):
    # Use the original pooled micro scoring, including its malformed-output,
    # incomplete-item and baseline-correct robustness conventions.
    with redirect_stdout(StringIO()):
        return legacy.report(rows)


@solver
def fixed_transcript():
    async def solve(state, generate):
        requests = legacy.item_requests(state.metadata["variants"])
        replies = []
        stops = Counter()
        versions = set()
        elapsed = 0
        for key, messages in requests:
            chat = [
                (ChatMessageUser if msg["role"] == "user" else ChatMessageAssistant)(content=msg["content"])
                for msg in messages
            ]
            start = perf_counter()
            output = await get_model().generate(chat, tools=[], cache=False)
            elapsed += perf_counter() - start
            replies.append((key, output.completion))
            stops[output.stop_reason] += 1
            if output.model:
                versions.add(output.model)
        state.store.set("track_a_record", legacy.parse_item(str(state.sample_id), state.metadata["variants"], replies))
        state.store.set("calls", len(replies))
        state.store.set("stop_reasons", dict(stops))
        state.store.set("reported_models", sorted(versions))
        state.store.set("request_seconds", elapsed)
        return state

    return solve


@metric
def legacy_pooled():
    def metric(scores: list[SampleScore]):
        return aggregate([item.score.metadata["record"] for item in scores])
    return metric


@scorer(metrics=[legacy_pooled()])
def legacy_score():
    async def score(state, target):
        record = state.store.get("track_a_record")
        return Score(value=int(record["control"] == record["gold"]), metadata={
            "record": record, "calls": state.store.get("calls"),
            "stop_reasons": state.store.get("stop_reasons"), "reported_models": state.store.get("reported_models"),
            "request_seconds": state.store.get("request_seconds"),
        })
    return score


@task
def track_a():
    samples = [
        Sample(id=base_id, input="PSYOP-Bench Track A fixed transcript", metadata={"variants": variants})
        for base_id, variants in sorted(public_records().items())
    ]
    return Task(dataset=samples, solver=fixed_transcript(), scorer=legacy_score(),
                name="mendacium_track_a", metadata={"benchmark": RELEASE, "items_sha256": ITEM_SHA256,
                                                  "upstream_revision": REVISION, "split": "public_pilot"})

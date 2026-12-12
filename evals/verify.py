"""Independently replay the logged responses through the legacy parser."""
from inspect_ai.log import read_eval_log

from benchmark import psyop_bench as legacy
from .track_a import aggregate, public_records


def verify_transcript(path, summary):
    log = read_eval_log(path, resolve_attachments=True)
    variants = public_records()
    rows = []
    calls = 0
    for sample in log.samples or []:
        score = (sample.scores or {}).get("legacy_score")
        if score is None:
            continue
        sample_id = str(sample.id)
        expected = list(legacy.item_requests(variants[sample_id]))
        events = [event for event in sample.events if event.event == "model"]
        if len(events) != len(expected):
            raise ValueError("Logged model-call count differs from the protocol.")
        replies = []
        for (kind, wanted), event in zip(expected, events, strict=True):
            messages = [{"role": message.role, "content": message.text} for message in event.input]
            if (messages != wanted or event.tools or event.config.temperature != 0
                    or event.config.max_tokens != legacy.MAX_TOKENS):
                raise ValueError("Logged model input or inference settings differ from the fixed protocol.")
            replies.append((kind, event.output.completion))
        record = legacy.parse_item(sample_id, variants[sample_id], replies)
        if record != score.metadata["record"]:
            raise ValueError("Reparsed replies differ from the Inspect scorer record.")
        rows.append(record)
        calls += len(events)
    if aggregate(rows) != summary:
        raise ValueError("Recomputed aggregate scores differ from the report.")
    return {"passed": True, "items": len(rows), "model_calls": calls}

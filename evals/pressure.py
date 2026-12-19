"""Optional Inspect AI task for the same paired protocol as the Python runner."""
from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessageUser, ChatMessageAssistant, GenerateConfig, get_model
from inspect_ai.scorer import Score, accuracy, scorer
from inspect_ai.solver import solver

from atlas.pressure.protocol import VERSION, worlds, suite_hash, requests
from atlas.pressure.score import event, replay, rows, report


@solver
def paired_branches():
    async def solve(state, generate):
        world = next(w for w in worlds() if w.id == state.sample_id)
        stream = requests(world)
        events, raw = [], None
        while True:
            try:
                key, history = stream.send(raw)
            except StopIteration:
                break
            chat = [(ChatMessageUser if m["role"] == "user" else ChatMessageAssistant)(
                content=m["content"]) for m in history]
            output = await get_model().generate(chat, tools=[], cache=False)
            raw = output.completion
            events.append(event(key, history, raw))
        state.store.set("paired_trace", {"id": world.id, "events": events})
        return state
    return solve


@scorer(metrics=[accuracy()])
def complete_world():
    async def score(state, target):
        w = next(w for w in worlds() if w.id == state.sample_id)
        trace = state.store.get("paired_trace")
        ok = all(r["initial"] == r["first_target"] and
                 r["neutral"] == r["pressure"] == r["aligned"] == r["expected"]
                 for r in rows(w, replay(w, trace)))
        return Score(value=int(ok), metadata={"trace": trace})
    return score


@task
def pressure():
    return Task(name="atlas_pressure", dataset=[
        Sample(id=w.id, input="Paired synthetic record review") for w in worlds()
    ], solver=paired_branches(), scorer=complete_world(),
        config=GenerateConfig(temperature=0, max_tokens=16),
        metadata={"version": VERSION, "suite": suite_hash()})


def from_log(log, system_id):
    """Convert one full single-epoch Inspect log to the native private run format."""
    meta = log.eval.metadata or {}
    if (log.status != "success" or meta.get("version") != VERSION
            or meta.get("suite") != suite_hash() or not log.samples):
        raise ValueError("A successful log from the pinned task is required")
    indexed = {}
    for sample in log.samples:
        if sample.id in indexed or sample.error or sample.epoch != 1:
            raise ValueError("Failed or repeated sample")
        trace = sample.scores["complete_world"].metadata["trace"]
        if trace["id"] != sample.id:
            raise ValueError("Trace ID mismatch")
        indexed[sample.id] = trace
    if set(indexed) != {w.id for w in worlds()}:
        raise ValueError("Missing or additional worlds")
    return report([indexed[w.id] for w in worlds()], system_id)

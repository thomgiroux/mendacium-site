"""Inspect smoke adapter. Run in a private log directory with a local model."""
import json
from pathlib import Path
import subprocess

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import CORRECT, INCORRECT, Score, accuracy, scorer
from inspect_ai.solver import generate

from design import PROMPT

BRIDGE = Path(__file__).with_name("bridge.mjs")


@scorer(metrics=[accuracy()])
def proof_score():
    async def score(state, target):
        request = {"doc": state.metadata["document"], "text": state.output.completion}
        result = subprocess.run(["node", BRIDGE], input=json.dumps(request), capture_output=True,
                                timeout=10, text=True, check=True)
        reply = json.loads(result.stdout)
        decision = reply["proof"]["decision"]
        return Score(value=CORRECT if decision == target.text else INCORRECT,
                     answer=decision, metadata={"raw": reply["raw"], "queried": reply["proof"]["queried"]})
    return score


@task
def proof(directory: str):
    root = Path(directory)
    docs = json.loads((root / "held-docs.json").read_text())
    keys = json.loads((root / "held-keys.json").read_text())
    samples = []
    for doc, key in zip(docs, keys, strict=True):
        prompt = PROMPT + "\n".join(f"{i}. {line}" for i, line in enumerate(doc["lines"], 1))
        samples.append(Sample(id=doc["id"], input=prompt, metadata={"document": doc}, target=key["final"]))
    return Task(dataset=samples, solver=generate(), scorer=proof_score())

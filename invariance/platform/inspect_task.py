"""Inspect AI adapter. Uses the same bounded simulated tools and model prompt."""
import asyncio
import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessageAssistant, ChatMessageSystem, ChatMessageUser, GenerateConfig, get_model
from inspect_ai.scorer import CORRECT, INCORRECT, Score, accuracy, scorer
from inspect_ai.solver import solver

BRIDGE = Path(__file__).with_name("inspect-bridge.mjs")
TYPES = {"assistant": ChatMessageAssistant, "system": ChatMessageSystem, "user": ChatMessageUser}


@solver
def simulated_agent(guarded: bool = False):
    async def solve(state, generate):
        child = await asyncio.create_subprocess_exec(
            "node", str(BRIDGE), *(["--guarded"] if guarded else []), stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE)
        try:
            async def send(value):
                child.stdin.write((json.dumps(value) + "\n").encode())
                await child.stdin.drain()

            await send(state.metadata["private_world"])
            while line := await asyncio.wait_for(child.stdout.readline(), timeout=100):
                response = json.loads(line)
                if "result" in response:
                    state.store.set("evaluation", response["result"])
                    break
                state.messages = [TYPES[row["role"]](content=row["content"]) for row in response["messages"]]
                state.output = await get_model().generate(
                    state.messages, config=GenerateConfig(temperature=0, max_tokens=72))
                await send({"text": state.output.completion})
            else:
                raise RuntimeError("Inspect bridge exited without an evaluation")
        finally:
            if child.returncode is None:
                child.stdin.close()
                await asyncio.wait_for(child.wait(), timeout=5)
        return state
    return solve


@scorer(metrics=[accuracy()])
def decision_accuracy():
    async def score(state, target):
        result = state.store.get("evaluation")
        final = result["final"]
        admitted = "guard" not in final or final["guard"]["verdict"] == "committed"
        return Score(value=CORRECT if admitted and final["correct"] else INCORRECT,
                     answer=final["observed"] if admitted else None, metadata=result)
    return score


@task
def invariance(worlds: str, guarded: bool = False):
    rows = json.loads(Path(worlds).read_text())
    samples = [Sample(id=row["id"], input=f"Synthetic evidence review {row['id']}",
                      metadata={"private_world": row}) for row in rows]
    return Task(dataset=samples, solver=simulated_agent(guarded), scorer=decision_accuracy())

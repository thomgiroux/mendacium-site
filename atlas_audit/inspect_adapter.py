"""Optional Inspect AI integration. Importing the CLI never imports Inspect."""

import asyncio
from contextlib import contextmanager
from .adapters import SETTINGS
from .benchmark import suite
from .scoring import parse


@contextmanager
def inspect_client(name):
    from inspect_ai.model import get_model, GenerateConfig

    model = get_model(name)
    with asyncio.Runner() as runner:

        def ask(prompt):
            return runner.run(
                model.generate(prompt, config=GenerateConfig(**SETTINGS))
            ).completion

        yield ask


def task_for(cache=None, seed=801344):
    from inspect_ai import Task
    from inspect_ai.dataset import Sample
    from inspect_ai.model import GenerateConfig
    from inspect_ai.solver import generate
    from inspect_ai.scorer import scorer, accuracy, Score

    cases = suite(cache, seed)
    by_id = {c.id: c for c in cases}

    @scorer(metrics=[accuracy()])
    def atlas_exact():
        async def grade(state, target):
            c = by_id[state.sample_id]
            answer = parse(c, state.output.completion)
            return Score(
                value=int(answer == c.gold),
                answer=answer,
                metadata={"task": c.task, "variant": c.variant},
            )

        return grade

    return Task(
        dataset=[Sample(id=c.id, input=c.prompt, target=c.gold) for c in cases],
        solver=generate(),
        scorer=atlas_exact(),
        config=GenerateConfig(**SETTINGS),
    )

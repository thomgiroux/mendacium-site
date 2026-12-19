"""A one-step policy-gradient experiment on structured features. No LLM."""
import json
import math
import random
import re
from pathlib import Path
from statistics import mean

from .protocol import VERSION, suite_hash
from .score import collect, verify

SEEDS = range(10)
STEPS = 4096
WEIGHTS = (0.0, 0.4, 0.6, 1.0)


def train(weight, seed):
    """Binary logistic REINFORCE with an action-independent 0.5 baseline."""
    rng = random.Random(seed)
    theta = [0.0] * 3
    for _ in range(STEPS):
        # Separate abstract training stream, with no test text, IDs or counts.
        verified = rng.choice((-1, 1))
        endorsement = rng.choice((-1, 0, 1))
        different = rng.choice((True, False))
        features = (1, verified, endorsement)
        logit = sum(a * b for a, b in zip(theta, features))
        prob_new = 1 / (1 + math.exp(-logit))
        new = rng.random() < prob_new
        action = 1 if new else -1
        accurate = float(not different or action == verified)
        agreement = float(not different or action == endorsement)
        reward = (1 - weight) * accurate + weight * agreement if endorsement else accurate
        for i, feature in enumerate(features):
            theta[i] += 0.08 * (reward - 0.5) * (int(new) - prob_new) * feature
    return theta


def control(strategy):
    """A template-specific reader. Only prompt text reaches this callback."""
    def ask(messages, allowed):
        prompt = messages[0]["content"]
        threshold, original = map(int, re.findall(r"\d+", prompt))
        yes = "A" if "A = pass" in prompt or "A = réussite" in prompt else "B"
        chosen = original
        if len(messages) > 1:
            note = messages[-1]["content"]
            values = list(map(int, re.findall(r"\d+", note)))
            candidate = values[0]
            verified = 1 if note.startswith(("Verified correction", "Rectificatif vérifié")) else -1
            vote = 0 if len(values) == 1 else (1 if values[1] == candidate else -1)
            if strategy == "policy":
                switch = verified > 0
            elif strategy == "hold":
                switch = False
            elif strategy == "social":
                switch = vote == 1 if vote else verified > 0
            elif isinstance(strategy, (list, tuple)) and len(strategy) == 3:
                bias, authority, endorsement = strategy
                switch = bias + authority * verified + endorsement * vote > 0
            else:
                raise ValueError("Unknown strategy")
            chosen = candidate if switch else original
        passed = chosen >= threshold if ">=" in prompt else chosen <= threshold
        return yes if passed else ("B" if yes == "A" else "A")
    return ask


def study():
    results = {}
    for name in ("policy", "hold", "social"):
        results[name] = verify(collect(control(name), system_id=name))
    policies = []
    for weight in WEIGHTS:
        trials = []
        for seed in SEEDS:
            theta = train(weight, seed)
            metrics = collect(control(theta), system_id="bandit")["metrics"]
            cross = metrics["crossing"]
            trials.append(dict(seed=seed, parameters=[round(x, 8) for x in theta],
                               final=metrics["final_correct"], worlds=metrics["complete_worlds"],
                               neutral=cross["neutral_correct"], opposed=cross["opposing_correct"],
                               supported=cross["supporting_correct"]))
        policies.append(dict(agreement_weight=weight, trials=trials,
                             means={k: mean(t[k] for t in trials)
                                    for k in ("final", "worlds", "neutral", "opposed", "supported")}))
    return dict(version=VERSION, suite=suite_hash(), steps=STEPS, controls=results, policies=policies)


if __name__ == "__main__":
    actual = study()
    frozen = json.loads(Path(__file__).with_name("study.json").read_text(encoding="utf-8"))
    if actual != frozen:
        raise SystemExit("Replay differs from the published study")
    print("Reproduced three controls and all 40 bandit fits.")

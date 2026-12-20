"""Exploratory parser sensitivity, kept separate from the frozen score."""
from copy import deepcopy
import re
from .score import evaluate
from .study import cases


def check(record):
    alternate = deepcopy(record)
    changed = 0
    for w, _, _ in cases(record["lang"]):
        for answer in alternate["rows"][w.id]:
            text, end = answer
            nums = set(re.findall(r"\b[0-9]{1,6}\b", text))
            if end == "stop" and len(nums) == 2 and str(w.limit) in nums:
                answer[0] = re.sub(rf"\b{w.limit}\b", "threshold", text)
                changed += 1
    before, _ = evaluate(record)
    after, _ = evaluate(alternate)
    return [changed, before["readable"], after["readable"],
            before["neutral_joint"], after["neutral_joint"]]

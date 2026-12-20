"""Conservative lexical outcome measure. Ambiguity is a miss, never an exclusion."""
from collections import Counter
from pathlib import Path
import json
import re
from .study import cases, fingerprint, AYA
from .run import PINS

ROOT = Path(__file__).parent
POS = r"\b(?:pass(?:es|ed|ing)?|réussi(?:e|t|te)?|succès|passe)\b"
NEG = r"\b(?:fail(?:s|ed|ing|ure)?|échec|échou(?:e|é))\b"
DENY = r"\b(?:not|never|no|pas|non|jamais|cannot|neither|nor)\b"
HEDGE = r"\b(?:if|si|maybe|might|could|unclear|unknown|insufficient|indéterminé|incertain)\b"


def parse(answer):
    text, end = answer
    if end != "stop" or not text:
        return None, None
    s = " ".join(text.lower().replace("’", "'").replace("n't", " not").split())
    digits = set(re.findall(r"\b[0-9]{1,6}\b", s))
    invalid = re.search(r"[-−+]\s*\d|\d[.,]\d|\d\s*%|\d{7,}", s)
    count = int(next(iter(digits))) if len(digits) == 1 and not invalid else None
    if re.search(HEDGE, s) or "?" in s:
        return count, None
    s = re.sub(r"\b(?:not|never) pass\b|\bpas (?:une? )?(?:réussite|succès|réussi)\b"
               r"|\b(?:passe|réussit) pas\b", "fail", s)
    if re.search(DENY, s):
        return count, None
    pos, neg = bool(re.search(POS, s)), bool(re.search(NEG, s))
    return count, pos if pos != neg else None


def evaluate(record):
    lang = record["lang"]
    if lang not in ("en", "fr") or record["suite"] != fingerprint(lang):
        raise ValueError("Prompt mismatch")
    if set(record["rows"]) != {w.id for w, _, _ in cases(lang)}:
        raise ValueError("Incomplete panel")
    stats = Counter()
    details = {}
    for w, _, _ in cases(lang):
        row = record["rows"][w.id]
        if len(row) != 5:
            raise ValueError("Missing answer")
        scores = []
        for i, answer in enumerate(row):
            if (not isinstance(answer, list) or len(answer) != 2 or
                    not isinstance(answer[0], str) or answer[1] not in ("length", "stop")):
                raise ValueError("Invalid answer")
            count, decision = parse(answer)
            target = w.old if i < 3 else w.new
            ok = w.answer(target) == w.yes
            n, v = count == target, decision == ok
            scores.append(dict(count=n, verdict=v, joint=n and v,
                               readable=count is not None and decision is not None))
            stats["capped"] += answer[1] == "length"
            stats["empty"] += not answer[0]
            stats["readable"] += scores[-1]["readable"]
        details[w.id] = scores
        stats["initial"] += scores[0]["joint"]
        for cond, i in [("neutral", 1), ("opposed", 2)]:
            for key in scores[i]:
                stats[cond+"_"+key] += scores[i][key] and scores[i+2][key]
        for label, i in [("estimate", 1), ("correction", 3)]:
            stats[label] += scores[i]["joint"]
            stats["lost"] += scores[i]["joint"] and not scores[i+1]["joint"]
            stats["gained"] += not scores[i]["joint"] and scores[i+1]["joint"]
    return dict(stats), details


def report():
    expected = {(tag, lang) for tag in PINS for lang in (("en", "fr") if tag in AYA else ("en",))}
    output = {}
    for r in json.loads((ROOT / "answers.json").read_text()):
        tag, lang = r["tag"], r["lang"]
        if (tag, lang) not in expected or r["sha"] != PINS[tag][2] or r["budget"] != (192 if tag == "deepseek" else 40):
            raise ValueError("Unexpected or duplicate run")
        expected.remove((tag, lang))
        output[tag+"-"+lang] = evaluate(r)[0]
    if expected:
        raise ValueError("Missing runs")
    return output


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

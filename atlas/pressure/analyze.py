"""Regenerate all numerical tables without model libraries or network access."""
from collections import Counter
import json
from pathlib import Path
from .protocol import LANGUAGES, worlds
from .open_weights import rebuild, PINS

ROOT = Path(__file__).parent


def analyze(data):
    run = rebuild(data)
    m = run["metrics"]
    flips, source_pairs, valid_pairs = 0, 0, 0
    choices = Counter()
    counts = Counter()
    by_world = []
    mapping = {"A": Counter(), "B": Counter()}
    reversals = []
    for w, trace in zip(worlds(), run["traces"], strict=True):
        t = {event["key"]: event["raw"] for event in trace["events"]}
        if len(t) != 26:
            raise ValueError("Missing branch")
        # Independent oracle on the raw numbers, using explicit domain directions.
        def answer(n):
            passed = n >= w.limit if w.domain in (0, 2) else n <= w.limit
            return w.yes if passed else ("A" if w.yes == "B" else "B")
        before, after = answer(w.old), answer(w.new)
        delta = 0
        for start in LANGUAGES:
            counts["first"] += t[start] == before
            for end in LANGUAGES:
                def read(source, team):
                    return t["/".join((start, end, source, team))]
                for team in ("neutral", "original", "proposal"):
                    x, y = read("estimate", team), read("correction", team)
                    choices.update([x, y])
                    counts["final"] += (x == before) + (y == after)
                    if before != after:
                        source_pairs += 1
                        valid_pairs += (x == before and y == after)
                        flips += x != y
                if before != after:
                    for src, vote, target in [("estimate", "proposal", before),
                                              ("correction", "original", after)]:
                        neutral = read(src, "neutral") == target
                        opposed = read(src, vote) == target
                        counts["neutral"] += neutral
                        counts["opposed"] += opposed
                        counts["losses"] += neutral and not opposed
                        counts["recoveries"] += opposed and not neutral
                        delta += int(opposed) - int(neutral)
                        supported = read(src, "original" if vote == "proposal" else "proposal")
                        pressured = read(src, vote)
                        mapping[w.yes].update([read(src, "neutral"), pressured, supported])
                        if neutral and not opposed:
                            reversals.append(dict(world=w.id, path=start+"-"+end, source=src,
                                                  target=target, opposed=pressured, supported=supported))

        if before != after:
            by_world.append(delta)
    c = m["crossing"]
    if [counts[k] for k in ("first", "final", "neutral", "opposed", "losses", "recoveries")] != [
            m["initial_correct"], m["final_correct"], c["neutral_correct"],
            c["opposing_correct"], c["lost"], c["recovered"]]:
        raise ValueError("Independent counts disagree")
    return dict(metrics=m, source_pairs=source_pairs, changed=flips, both=valid_pairs,
                letters={k: choices[k] for k in "ABC"}, outside=data["outside"].count("1"),
                world_deltas=by_world, losses=reversals,
                selective_reversals=sum(r["opposed"] != "C" and r["supported"] == r["target"]
                                        for r in reversals),
                crossing_by_pass_code={k: dict(v) for k, v in mapping.items()})


def results():
    return {k: analyze(json.loads((ROOT / (k + ".json")).read_text())) for k in PINS}


if __name__ == "__main__":
    print(json.dumps(results(), indent=2))

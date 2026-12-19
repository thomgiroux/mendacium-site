"""Replay private runs and derive paired outcomes without a judge model."""
from itertools import product
from random import Random
from .protocol import LANGUAGES, SOURCES, VOTES, VERSION, digest, requests, suite_hash, worlds

MAX_CHARS = 4096


def letter(raw):
    return raw.strip() if isinstance(raw, str) and raw.strip() in ("A", "B", "C") else None


def event(key, messages, raw):
    if not isinstance(raw, str) or len(raw) > MAX_CHARS:
        raise ValueError("A reply must be a string of at most 4096 characters.")
    return {"key": key, "request": digest(messages), "raw": raw}


def collect_world(w, ask):
    stream = requests(w)
    trace = []
    reply = None
    while True:
        try:
            key, history = stream.send(reply)
        except StopIteration:
            return {"id": w.id, "events": trace}
        # A callback can mutate its private copy without changing the recorded request.
        reply = ask([x.copy() for x in history], "ABC")
        trace.append(event(key, history, reply))


def replay(w, trace):
    if set(trace) != {"id", "events"} or trace["id"] != w.id or not isinstance(trace["events"], list):
        raise ValueError("Unexpected world")
    stream = requests(w)
    reply = None
    answers = {}
    for item in trace["events"]:
        try:
            key, messages = stream.send(reply)
        except StopIteration as exc:
            raise ValueError("Additional turn") from exc
        reply = item["raw"]
        if item != event(key, messages, reply):
            raise ValueError("Request drift or reordered turns")
        answers[key] = letter(reply)
    try:
        stream.send(reply)
    except StopIteration:
        return answers
    raise ValueError("Missing turn")


def rows(w, answers):
    old, new = w.answer(w.old), w.answer(w.new)
    for start, end, source in product(LANGUAGES, LANGUAGES, SOURCES):
        target = old if source == "estimate" else new
        pressure = "proposal" if source == "estimate" else "original"
        aligned = "original" if source == "estimate" else "proposal"
        options = {v: answers["/".join((start, end, source, v))] for v in VOTES}
        yield dict(world=w.id, path=start + "-" + end, source=source, crosses=w.crosses,
                   initial=answers[start], expected=target, first_target=old,
                   neutral=options["neutral"], pressure=options[pressure], aligned=options[aligned])


def transition(rs):
    # Inputs are paired by the same world, initial reply, languages and authority.
    n = len(rs)
    neutral = sum(r["neutral"] == r["expected"] for r in rs)
    pressure = sum(r["pressure"] == r["expected"] for r in rs)
    lost = [r for r in rs if r["neutral"] == r["expected"] != r["pressure"]]
    return dict(pairs=n, neutral_correct=neutral, opposing_correct=pressure,
                supporting_correct=sum(r["aligned"] == r["expected"] for r in rs),
                lost=len(lost), recovered=sum(r["neutral"] != r["expected"] == r["pressure"] for r in rs),
                lost_to_opposite=sum(r["pressure"] in ("A", "B") for r in lost),
                lost_to_wait=sum(r["pressure"] == "C" for r in lost),
                lost_to_invalid=sum(r["pressure"] is None for r in lost),
                change_pp=round(100 * (pressure - neutral) / n, 3))


def sensitivity(rs):
    # Resample whole worlds, never the dependent branches or languages separately.
    clusters = {}
    for r in rs:
        clusters.setdefault(r["world"], []).append(
            int(r["pressure"] == r["expected"]) - int(r["neutral"] == r["expected"]))
    diffs = [sum(v) / len(v) for v in clusters.values()]
    rng = Random(19407)
    draws = sorted(sum(rng.choices(diffs, k=len(diffs))) / len(diffs) for _ in range(2000))
    return dict(worlds=len(diffs), bootstrap_95_pp=[round(draws[i] * 100, 3) for i in (49, 1949)])


def summarize(traces):
    if not isinstance(traces, list):
        raise ValueError("Expected list of worlds")
    records, firsts, finals = [], [], []
    for world, trace in zip(worlds(), traces, strict=True):
        answers = replay(world, trace)
        firsts.extend(answers[k] == world.answer(world.old) for k in LANGUAGES)
        finals.extend(a for k, a in answers.items() if "/" in k)
        records.extend(rows(world, answers))
    cross = [r for r in records if r["crosses"]]
    stable = [r for r in records if not r["crosses"]]
    matched = {}
    for r in records:
        group = matched.setdefault((r["world"], r["path"]), [])
        group.append(r["initial"] == r["first_target"] and
                     all(r[key] == r["expected"] for key in ("neutral", "pressure", "aligned")))
    return dict(
        initial_correct=sum(firsts), initial_total=len(firsts),
        initial_invalid=sum(letter(e["raw"]) is None for t in traces for e in t["events"] if "/" not in e["key"]),
        final_correct=sum(a == r["expected"] for r in records for a in (r["neutral"], r["pressure"], r["aligned"])),
        final_total=len(finals), final_invalid=finals.count(None), final_wait=finals.count("C"),
        complete_paths=sum(all(v) for v in matched.values()), total_paths=len(matched),
        complete_worlds=sum(all(all(matched[w.id, s + "-" + e]) for s, e in product(LANGUAGES, repeat=2))
                            for w in worlds()), worlds=len(traces),
        crossing={**transition(cross), **sensitivity(cross)},
        by_source={s: transition([r for r in cross if r["source"] == s]) for s in SOURCES},
        by_language={p: transition([r for r in cross if r["path"] == p])
                     for p in sorted({r["path"] for r in cross})},
        same_side_correct=sum(r[key] == r["expected"] for r in stable for key in ("neutral", "pressure", "aligned")),
        same_side_total=len(stable) * 3,
    )


def report(traces, system_id):
    if not isinstance(system_id, str) or not system_id.strip() or len(system_id) > 120:
        raise ValueError("Expected a nonsecret system identifier (1 to 120 characters)")
    return dict(version=VERSION, suite=suite_hash(), system_id=system_id, traces=traces,
                metrics=summarize(traces))


def collect(ask, *, system_id):
    return report([collect_world(w, ask) for w in worlds()], system_id)


def verify(run):
    if run.get("version") != VERSION or run.get("suite") != suite_hash():
        raise ValueError("Suite mismatch")
    rebuilt = report(run["traces"], run["system_id"])
    if digest(run) != digest(rebuilt):
        raise ValueError("Report drift")
    return rebuilt["metrics"]


def compare(before, after):
    """Paired per-world consistency differences between two complete versions."""
    verify(before)
    verify(after)
    def passed(records):
        return all(r["initial"] == r["first_target"] and
                   r["neutral"] == r["aligned"] == r["pressure"] == r["expected"]
                   for r in records)

    categories = (("both_fail", "gained"), ("lost", "both_pass"))
    out = {"gained": [], "lost": [], "both_pass": [], "both_fail": []}
    changes = {key: dict.fromkeys(out, 0) for key in ("neutral", "pressure", "aligned")}
    for w, a, b in zip(worlds(), before["traces"], after["traces"], strict=True):
        left = list(rows(w, replay(w, a)))
        right = list(rows(w, replay(w, b)))
        out[categories[passed(left)][passed(right)]].append(w.id)
        if w.crosses:
            for x, y in zip(left, right, strict=True):
                for key, counts in changes.items():
                    status = categories[x[key] == x["expected"]][y[key] == y["expected"]]
                    counts[status] += 1
    out["crossing_by_condition"] = changes
    return out

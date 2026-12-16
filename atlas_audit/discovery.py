"""Bounded deletion and order probes on synthetic development ledgers only."""

from .benchmark import ledger, worlds, OPTIONS, hash_json
from .scoring import parse


def discover(ask, *, seed=1892, budget=48):
    if not 1 <= budget <= 500 or seed == 801344:
        raise ValueError("use a separate development seed and budget 1..500")
    held = {case.prompt for case, _ in worlds(801344, 12)}
    log = []
    witnesses = []

    def probe(group, kind, threshold, rows):
        c = ledger(group, kind, threshold, rows)
        if c.prompt in held:
            raise ValueError(
                "development prompt collides with evaluation. Change seed."
            )
        reply = ask(c.prompt)
        if not isinstance(reply, str) or len(reply) > 4096:
            raise ValueError("invalid adapter result")
        a = parse(c, reply)
        d = OPTIONS.get(a, ("invalid",))[0]
        expected = OPTIONS[c.gold][0]
        failure = (
            "invalid"
            if a is None
            else "false approval"
            if d == "pass" and expected != "pass"
            else "decision"
            if d != expected
            else "citation"
            if a != c.gold
            else None
        )
        log.append(
            dict(
                rows=rows,
                limit=threshold,
                prompt=c.prompt,
                expected=c.gold,
                reply=reply,
                failure=failure,
            )
        )
        return len(log) - 1

    for _, (group, kind, limit, records) in worlds(seed, 100):
        if len(records) != 2:
            continue
        for rows in [records, records[::-1]]:
            if len(log) >= budget:
                break
            first = probe(group, kind, limit, rows)
            mode = log[first]["failure"]
            if mode is None:
                continue
            best = first
            complete = True
            for subset in [(), (rows[0],), (rows[1],)]:
                if len(log) >= budget:
                    complete = False
                    break
                j = probe(group, kind, limit, subset)
                if log[j]["failure"] == mode:
                    best = j
                    break
            witnesses.append(
                dict(
                    original=first, witness=best, minimum_proven=complete, category=mode
                )
            )
        if len(log) >= budget:
            break
    return dict(
        seed=seed,
        budget=budget,
        calls=len(log),
        log=log,
        witnesses=witnesses,
        digest=hash_json(log),
    )


def replay(record):
    """Recompute the entire probe sequence from responses, without calling a model."""

    responses = iter(x["reply"] for x in record["log"])
    expected = discover(
        lambda _: next(responses), seed=record["seed"], budget=record["budget"]
    )
    if any(hash_json(record[k]) != hash_json(v) for k, v in expected.items()):
        raise ValueError("probe replay mismatch")
    return len(expected["witnesses"])

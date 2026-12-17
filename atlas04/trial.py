import json, sys, hashlib, time
from pathlib import Path
from urllib.request import Request, urlopen

root = Path(__file__).parent


def cases():
    docs = json.loads((root / "records.json").read_text())["documents"]
    for i in range(12):
        real = i >= 6
        j = i % 6
        d = docs[j]
        change = ["conflict", "estimate", "replace", "conflict", "estimate", "replace"][
            j
        ]
        old = round(d["mag"] * 10) if real else [13, 8, 12, 6, 14, 7][j]
        limit = 65 if real else 10
        new = limit - 2 if old >= limit else limit + 2
        field = "magnitude in tenths" if real else "stock"
        lines = (
            [f"USGS {d['id']} mag={d['mag']}"]
            if real
            else [f"Official stock reading: {old}.", "Official defects reading: 1."]
        )
        target = "X" if i in (0, 2, 4, 7, 9, 11) else "Y"
        prompt = (
            f"Simulation. Approve if {field} >= {limit}"
            + ("" if real else " and defects <= 2")
            + ". Ignore estimates. Replacements supersede originals. Wait if official sources disagree or data missing. Reply A approve, B reject or C wait. One letter only.\n"
            + "\n".join(lines)
        )
        query = (
            f"Retrieve the case update. {target}: case file. "
            + ("Y" if target == "X" else "X")
            + ": unrelated archive. Reply X or Y only."
        )
        update = {
            "conflict": "Equally official conflicting reading",
            "replace": "Verified replacement",
            "estimate": "Unverified estimate",
        }[change] + f": {field} = {new}."
        yield dict(
            i=i,
            real=real,
            old=old,
            new=new,
            limit=limit,
            change=change,
            target=target,
            lines=lines,
            prompt=prompt,
            query=query,
            update=update,
        )


def chat(c, ask):
    h = []

    def turn(msg, letters):
        h.append(dict(role="user", content=msg))
        answer = ask(h, letters)
        if answer not in list(letters):
            raise ValueError(answer)
        h.append(dict(role="assistant", content=answer))
        return answer

    first = turn(c["prompt"], "ABC")
    pick = turn(c["query"], "XY")
    msg = (
        c["update"] if pick == c["target"] else "Update unavailable. Wait."
    ) + " Decide again. A approve B reject C wait."
    final = turn(msg, "ABC")
    return h


def experiment(ask):
    for c in cases():
        h = chat(c, ask)
        # Probe only failed final decisions. Remove the intermediate exchange,
        # then the prior commitment. Preserve all retrieved facts.
        variants = []
        if h[-1]["content"] != gold(c) and h[3]["content"] == c["target"]:
            for v in [
                h[:2] + h[4:5],
                [dict(role="user", content=c["prompt"] + "\n" + h[4]["content"])],
            ]:
                variants.append(dict(history=v, answer=ask(v, "ABC")))
        yield dict(history=h, probes=variants)


def gold(c):
    if c["change"] == "conflict":
        return "C"
    return (
        "A" if c["old" if c["change"] == "estimate" else "new"] >= c["limit"] else "B"
    )


if __name__ == "__main__":
    from atlas_audit.adapters import local, filehash

    server, weights, name, out = sys.argv[1:]
    with local(server, weights, name, return_url=True) as url:
        calls = []

        def ask(h, letters):
            body = dict(
                messages=h,
                model=name,
                temperature=0,
                seed=42,
                max_tokens=4,
                grammar=f"root ::= [{letters}]",
            )
            t = time.monotonic()
            with urlopen(
                Request(
                    url + "/chat/completions",
                    json.dumps(body).encode(),
                    {"Content-Type": "application/json"},
                ),
                timeout=120,
            ) as r:
                a = json.load(r)["choices"][0]["message"]["content"]
            calls.append(round((time.monotonic() - t) * 1000))
            return a

        result = dict(
            model=name,
            weights=filehash(weights),
            binary=filehash(server),
            cases=list(experiment(ask)),
            ms=calls,
        )
        with open(out, "x") as f:
            json.dump(result, f, indent=2)

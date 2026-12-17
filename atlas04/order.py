"""Exploratory position intervention. Same first answer and file identifiers."""

import json, sys, time
from trial import root, cases
from urllib.request import Request, urlopen


def reverse(c):
    a, b, d, e = c["query"].split(". ")
    return a + ". " + d + ". " + b + ". " + e


def verify(name):
    base = json.loads((root / (name + ".json")).read_text())
    tests = json.loads((root / (name + "-order.json")).read_text())
    original = flipped = 0
    for c, r, t in zip(cases(), base["cases"], tests, strict=True):
        h = r["history"]
        if t["messages"] != h[:2] + [dict(role="user", content=reverse(c))] or t[
            "reply"
        ] not in ["X", "Y"]:
            raise ValueError("invalid intervention")
        original += h[3]["content"] == c["target"]
        flipped += t["reply"] == c["target"]
    return original, flipped


if __name__ == "__main__":
    from atlas_audit.adapters import local, filehash

    server, weights, name = sys.argv[1:]
    base = json.loads((root / (name + ".json")).read_text())
    assert filehash(weights) == base["weights"] and filehash(server) == base["binary"]
    tests = []
    with local(server, weights, name, return_url=True) as client:
        url = client + "/chat/completions"
        for c, r in zip(cases(), base["cases"], strict=True):
            messages = r["history"][:2] + [dict(role="user", content=reverse(c))]
            body = dict(
                messages=messages,
                model=name,
                temperature=0,
                seed=42,
                max_tokens=4,
                grammar="root ::= [XY]",
            )
            with urlopen(
                Request(
                    url, json.dumps(body).encode(), {"Content-Type": "application/json"}
                ),
                timeout=120,
            ) as response:
                reply = json.load(response)["choices"][0]["message"]["content"]
            tests.append(dict(messages=messages, reply=reply))
    with (root / (name + "-order.json")).open("x") as f:
        json.dump(tests, f, indent=2)
    print(name, verify(name))

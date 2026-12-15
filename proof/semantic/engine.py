"""Field linking is a hypothesis. Integer grounding and policy are separate."""

import re
from hashlib import sha256
import json


def digest(obj):
    return sha256(
        json.dumps(
            obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode()
    ).hexdigest()


def quantity(text):
    nums = re.findall(r"[0-9]+", text)
    if (
        len(nums) != 1
        or len(nums[0]) > 9
        or re.search(
            r"[-+~<>]\s*\d|\d%|\b(not|no|never|possibly|about|estimated|roughly|unclear|unknown|perhaps|under|over)\b",
            text,
            re.I,
        )
    ):
        return None
    return int(nums[0])


def normalize(text):
    return " ".join(re.findall("[a-z]+", text.lower()))


def grams(text):
    return {text[i : i + 3] for i in range(len(text) - 2)}


def lexical(a, b):
    a, b = grams(a), grams(b)
    return len(a & b) / max(1, len(a | b))


def decide(doc, values):
    yes = unknown = 0
    for x, c in zip(values, doc["clauses"]):
        if x is None:
            unknown += 1
        elif (x - c["limit"]) * (1 if c["op"] == ">=" else -1) >= 0:
            yes += 1
    return (
        "approve"
        if yes >= doc["k"]
        else "reject"
        if yes + unknown < doc["k"]
        else "abstain"
    )


def extract(doc, aliases, encoder=None, hybrid=False, budget=1):
    labels = doc["labels"] + doc.get("exclusions", [])

    def link(texts):
        normalized = list(map(normalize, texts))
        if encoder:
            vectors = encoder(labels + normalized)
            scores = vectors[len(labels) :] @ vectors[: len(labels)].T
        for i, text in enumerate(normalized):
            lex = [
                max(
                    [
                        lexical(text, normalize(a))
                        for a in [label] + aliases.get(label, [])
                    ]
                )
                for label in labels
            ]
            exact = [
                j
                for j, label in enumerate(labels)
                if any(
                    " " + normalize(a) + " " in " " + text + " "
                    for a in [label] + aliases.get(label, [])
                )
            ]
            if (not encoder or hybrid) and len(exact) == 1:
                yield exact[0] if exact[0] < len(doc["labels"]) else None, 1.0
                continue
            row = scores[i] if encoder else lex
            first, second = sorted(range(len(row)), key=row.__getitem__, reverse=True)[
                :2
            ]
            top = float(row[first])
            valid = top >= (0.30 if encoder else 0.24) and top - row[second] >= 0.07
            yield first if valid and first < len(doc["labels"]) else None, round(top, 6)

    claims = []

    def read(source, text):
        start = 0
        lines = text.split("\n")
        for line, (field, score) in zip(lines, link(lines)):
            end = start + len(line.encode())
            claims.append(
                dict(
                    source=source,
                    start=start,
                    end=end,
                    quote=line,
                    field=field,
                    similarity=score,
                    value=quantity(line),
                )
            )
            start = end + 1

    def reduce_claims():
        result = []
        for j in range(len(doc["labels"])):
            rows = [c for c in claims if c["field"] == j]
            rev = max((c["source"] >= 0 for c in rows), default=False)
            found = {c["value"] for c in rows if (c["source"] >= 0) == rev}
            result.append(found.pop() if len(found) == 1 else None)
        return result

    read(-1, doc["primary"])
    before = reduce_claims()
    chosen = None
    if budget and None in before and doc["archive"]:
        candidates = [
            (score, i)
            for i, (j, score) in enumerate(link([a["title"] for a in doc["archive"]]))
            if j is not None and before[j] is None
        ]
        if candidates:
            chosen = max(candidates)[1]
            read(chosen, doc["archive"][chosen]["text"])
    values = reduce_claims()
    return dict(
        version="proof-0.2",
        document=digest(doc),
        claims=claims,
        opened=chosen,
        values=values,
        decision=decide(doc, values),
        before=before,
    )

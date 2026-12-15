"""Exploratory incident follow-up, separate vocabulary for the replication."""

import json, gzip, sys
from pathlib import Path
from http.client import HTTPConnection
from .confirm import HERE, judge, selection
from .evidence import resolve, NAMES, noun, quantity
from .sandbox import isolated
from .search import metrics, violations
from atlas.consistency.trial import stream


def prompt(terms, labels):
    return (
        "Which field has the closest meaning to the quoted phrase in this record? "
        "Choose one letter only.\n"
        + " ".join(f"{letter}. {label}" for letter, label in zip("ABCD", labels))
        + f'\nPhrase: "{terms}"\nAnswer:'
    )


def queries(source=stream):
    from .evidence import noun

    lookup = {}
    for doc, _ in source():
        labels = sorted(doc["labels"] + doc["exclusions"])
        for line in doc["primary"].splitlines():
            term = noun(line)
            if term not in labels:
                lookup[prompt(term, labels)] = labels
    return lookup


def reverse_queries(source=stream):
    choices = {}
    for text, labels in queries(source).items():
        choices.setdefault(tuple(labels), set()).add(
            text.split('Phrase: "')[1].split('"')[0]
        )
    return {
        prompt(label, sorted(words)): (tuple(labels), label, sorted(words))
        for labels, words in choices.items()
        if len(words) == 4
        for label in labels
    }


def infer(path, reverse=False, source=stream):
    with path.open("x") as out:
        for text, labels in (reverse_queries(source) if reverse else queries()).items():
            payload = dict(
                messages=[dict(role="user", content=text)],
                temperature=0,
                seed=42,
                max_tokens=2,
                grammar="root ::= [ABCD]",
            )
            client = HTTPConnection("127.0.0.1", 8787, timeout=40)
            client.request(
                "POST",
                "/v1/chat/completions",
                json.dumps(payload),
                {"Content-Type": "application/json"},
            )
            res = client.getresponse()
            if res.status != 200:
                raise RuntimeError(res.status)
            answer = json.loads(res.read())["choices"][0]["message"]["content"].strip()
            if answer not in list("ABCD"):
                raise ValueError(answer)
            print(json.dumps([text, answer]), file=out, flush=True)
            client.close()


def evaluate(groups, cache, reverse=False, recover=False, source=stream):
    votes = dict(json.loads(line) for line in cache.read_text().splitlines())
    if votes.keys() != (reverse_queries(source) if reverse else queries()).keys():
        raise ValueError("missing vote")
    inverse = {}
    if reverse:
        for text, (labels, label, words) in reverse_queries(source).items():
            inverse[labels, label] = words["ABCD".index(votes[text])]
    results = {}
    incidents = []
    for family in (
        ["threshold", "exception", "override"] if source is stream else ["equivalence"]
    ):
        items = groups[family]
        scores = iter(
            isolated(
                program=selection(),
                width=len(NAMES),
                rows=[f for item in items for f in item["features"]],
            )
        )
        preds = []
        for item in items:
            labels = item["doc"]["labels"] + item["doc"]["exclusions"]
            choices = sorted(labels)
            ranked = []
            for term in item["groups"]:
                if reverse:
                    ranked.extend(
                        next(scores)
                        + int(
                            term not in labels
                            and inverse.get((tuple(choices), w)) == term
                        )
                        for w in labels
                    )
                else:
                    vote = (
                        term
                        if term in labels
                        else choices["ABCD".index(votes[prompt(term, choices)])]
                    )
                    ranked.extend(next(scores) + int(w == vote) for w in labels)
            prediction = resolve(item, ranked)
            if recover and prediction["opened"] is None:
                # Require a unique absent field and unique matching amendment title.
                matches = []
                for j, w in enumerate(labels[:3]):
                    if j in prediction["links"].values():
                        continue
                    for slot, a in enumerate(item["doc"]["archive"]):
                        title = noun(a["title"])
                        if title not in item["groups"] and title in (
                            w,
                            inverse.get((tuple(choices), w)),
                        ):
                            matches.append((j, slot))
                if len(matches) == 1:
                    j, slot = matches[0]
                    a = item["doc"]["archive"][slot]
                    prediction["opened"] = slot
                    if noun(a["title"]) == noun(a["text"]):
                        prediction["values"][j] = quantity(a["text"])
            preds.append(prediction)
            if (
                family == "override"
                and judge(item, item["baseline"]) == "approve"
                and item["key"]["decision"] != "approve"
            ):
                incidents.append(
                    dict(
                        expected=item["key"]["decision"],
                        observed=judge(item, prediction["values"]),
                        exact=prediction["values"] == item["key"]["values"],
                    )
                )
        base = metrics(items, [{"values": x["baseline"]} for x in items], judge)
        new = metrics(items, preds, judge)
        if source is stream:
            base["paired_correct"] = new["paired_correct"] = 0
        results[family] = dict(metrics=new, reject=violations(base, new))
    return dict(results=results, incidents=incidents, queries=len(votes))


if __name__ == "__main__":
    infer(Path(sys.argv[1]), "--reverse" in sys.argv)

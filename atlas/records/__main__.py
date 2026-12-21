"""Export anonymous prompts or grade a JSONL response file."""
import argparse
import json
from pathlib import Path
from .bench import digest, groups, score, GRAMMAR


def prompts():
    for k, rows in groups():
        for i, (q, _) in enumerate(rows):
            yield {"id": k + "/" + str(i), "prompt": q}


def grade(lines):
    answers = {k: [None]*4 for k, _ in groups()}
    ids = {p["id"] for p in prompts()}
    for line in lines:
        row = json.loads(line)
        if row["id"] not in ids:
            raise ValueError("Duplicate or unknown ID")
        ids.remove(row["id"])
        k, i = row["id"].split("/")
        answers[k][int(i)] = row["answer"]
    if ids:
        raise ValueError("Missing answers")
    return score(answers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["export", "grade", "grammar", "replay"])
    parser.add_argument("--file", type=Path)
    args = parser.parse_args()
    if args.action == "export":
        for p in prompts():
            print(json.dumps(p))
    elif args.action == "grammar":
        print(GRAMMAR)
    elif args.action == "grade":
        if not args.file:
            parser.error("Supply --file with JSONL responses")
        with args.file.open(encoding="utf-8") as f:
            print(json.dumps(dict(suite=digest(), metrics=grade(f)), indent=2))
    else:
        from .report import results
        print(json.dumps(results(), indent=2))


if __name__ == "__main__":
    main()

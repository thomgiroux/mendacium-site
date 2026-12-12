"""Run the actual Node analysis runtime against the pinned development or final partition."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from common import LABELS, latency, measure, splits

PINNED_FILES = {
    "test": "42494504acb8bb6fa3556fd23d0d246c563e13c13110679685d13c9b69267519",
    "train": "0d6d4c2e098e0f139bbf61f9b0b1225ba3329d05ef0f68799d8370088c4b525a",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("train")
    parser.add_argument("test")
    parser.add_argument("--final", action="store_true")
    args = parser.parse_args()
    for name in PINNED_FILES:
        if hashlib.sha256(Path(getattr(args, name)).read_bytes()).hexdigest() != PINNED_FILES[name]:
            raise SystemExit(f"{name} does not match the pinned dataset")
    train, dev, final = splits(args.train, args.test)
    report = {}
    for name, rows, versions in (
        [("final", final, ("v2",))] if args.final else [
            ("development", dev, ("v1", "v2")),
            ("common_sample", sorted(dev, key=lambda row: hashlib.sha256(row["id"].encode()).hexdigest())[:60], ("v1", "v2")),
        ]
    ):
        report[name] = {"chunks": len(rows)}
        for version in versions:
            # Pass content only. Gold labels and source IDs never enter the runtime.
            result = subprocess.run(
                ["node", str(Path(__file__).with_name("score-runtime.mjs"))],
                input=json.dumps(dict(rows=[{"text": row["text"]} for row in rows], version=version)),
                text=True, check=True, capture_output=True,
            )
            values = json.loads(result.stdout)
            metrics = measure([[int(label in item["labels"]) for label in LABELS] for item in values], rows, .5)
            report[name][version] = dict(metrics=metrics, latency=latency([item["time"] for item in values]))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

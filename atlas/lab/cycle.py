"""Run a new development search and produce a local proposal without opening any holdout."""

import gzip, json, sys
from pathlib import Path
from .search import start, name
from .discover import discover


def run(root, out):
    start(root, out)
    chosen = json.loads((out / "selected.json").read_text())
    rows = [
        json.loads(line) for line in (out / "memory.jsonl").read_text().splitlines()
    ]
    train, valid = json.load(gzip.open(out / "development.gz"))
    witnesses = discover(train, chosen["program"])
    (out / "witnesses.json").write_text(json.dumps(witnesses, indent=2))
    lines = [
        "# Development only",
        "",
        f"Selected expression `{name(chosen['program'])}`. No release decision.",
        f"Training documents with a false-approval subset: {len(witnesses['minimal'])} of {len(train) // 2} controls.",
        "",
    ]
    for a in rows:
        m = a["validation"]
        lines.extend(
            [
                f"## Cycle {a['cycle']} · {a['id'][:8]} · {a['status']}",
                a["hypothesis"],
                f"Validation gave {m['exact']} complete vectors, {m['covered']} decisions and {m['false']} false approvals in {len(valid)} documents.",
                "Blocked on " + ", ".join(a["reasons"])
                if a.get("reasons")
                else "Retained for comparison only.",
                "",
            ]
        )
    (out / "report.md").write_text("\n".join(lines))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

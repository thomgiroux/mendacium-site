"""One command, fixed candidate budget. Output stays in a new local directory."""

from pathlib import Path
import sys, subprocess
from atlas.run import run
from atlas.replay.report import export


def execute(models, out):
    out.mkdir(parents=True, exist_ok=False)
    run("search", models, out / "one")
    # Do not continue if the history fails to reproduce the frozen selection.
    import json

    chosen = json.loads((out / "one/lock.json").read_text())["selected"]
    if chosen != ["context", "focus"]:
        raise RuntimeError(
            "Selection drift. Review development history before confirmation."
        )
    run("confirm", models, out / "one")
    for module, path in [
        ("atlas.scope.study", "two"),
        ("atlas.consistency.trial", "three.jsonl"),
    ]:
        subprocess.run(
            [sys.executable, "-m", module, str(models), str(out / path)], check=True
        )
    export(out)


if __name__ == "__main__":
    execute(Path(sys.argv[1]), Path(sys.argv[2]))

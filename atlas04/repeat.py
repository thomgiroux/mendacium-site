"""One-command replay or isolated local inference in a new directory."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

base = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--weights", type=Path)
parser.add_argument("--server", default="llama-server")
parser.add_argument("--output", type=Path)
args = parser.parse_args()
if not args.weights:
    if args.output:
        parser.error("use --weights for new runs")
    subprocess.run([sys.executable, base / "atlas04/report.py"], check=True)
else:
    server = shutil.which(args.server)
    if not server or not args.output:
        parser.error("provide llama-server and a fresh --output directory")
    out = args.output.resolve()
    out.mkdir(parents=True)
    for name in [
        "atlas04/check.mjs",
        "atlas04/trial.py",
        "atlas04/order.py",
        "atlas04/report.py",
        "atlas04/records.json",
        "proof/core.mjs",
        "invariance/guard/guard.mjs",
        "atlas_audit/adapters.py",
    ]:
        (out / name).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(base / name, out / name)

    def run(script, *params):
        subprocess.run(
            [sys.executable, "atlas04/" + script + ".py", *params],
            check=True,
            cwd=out,
            env={**os.environ, "PYTHONPATH": str(out)},
        )

    params = [str(Path(server).resolve()), str(args.weights.resolve()), "local"]
    run("trial", *params, "atlas04/local.json")
    run("order", *params)
    run("report", "--local", "--write")

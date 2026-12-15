"""No inherited environment, cwd or descriptors except the three pipes."""

import json, sys, subprocess, tempfile
from pathlib import Path


def isolated(**request):
    payload = json.dumps(request, allow_nan=False)
    if len(payload) > 7_000_000:
        raise ValueError("input budget")
    with tempfile.TemporaryDirectory() as cwd:
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-S",
                "-B",
                str(Path(__file__).with_name("worker.py").resolve()),
            ],
            cwd=cwd,
            env={},
            close_fds=True,
            input=payload,
            capture_output=True,
            text=True,
            timeout=12,
            check=True,
        )
        return json.loads(result.stdout)

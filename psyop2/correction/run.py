"""Run pinned GGUF models on loopback. No provider calls or private inputs."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import zlib
from urllib.request import urlopen, Request
from ..summaries.run import PINS,local,URL
from .design import collect

def run(tag, server, shard):
    if tag not in ("gemma","global","q15") or shard not in ("0","1","2","3"):
        raise ValueError("Unknown model or shard")
    repo, filename, sha = PINS[tag]
    weights = Path(filename)
    if not weights.exists():
        subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "360", "-o", filename,
                        f"https://huggingface.co/{repo}/resolve/main/{filename}"], check=True)
    with weights.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError("Weight hash mismatch")
    with open("server.log", "w") as log:
        proc = subprocess.Popen([server, "-m", filename, "--alias", tag, "--host", "127.0.0.1",
                                 "--port", "8732", "-c", "4096", "-np", "1", "-t", "4", "-tb", "4",
                                 "--no-webui", "--jinja"], stderr=log)
    try:
        for _ in range(360):
            if proc.poll() is not None:
                raise RuntimeError(Path("server.log").read_text()[-1400:])
            try:
                with urlopen(URL + "/health", timeout=2) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(.25)
        else:
            raise TimeoutError("Model load")
        payload=dict(tag=tag,sha=sha,shard=shard,**collect(local(tag),int(shard)))
        print("RISK48", base64.b64encode(zlib.compress(json.dumps(payload).encode())).decode())
    finally:
        proc.terminate()
        proc.wait(timeout=15)


if __name__ == "__main__":
    run(*sys.argv[1:])

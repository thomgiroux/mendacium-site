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
PINS=dict(PINS,phi=('bartowski/microsoft_Phi-4-mini-instruct-GGUF','microsoft_Phi-4-mini-instruct-Q4_K_M.gguf','01999f17c39cc3074afae5e9c539bc82d45f2dd7faa3917c66cbef76fce8c0c2'),
    llama=('bartowski/Llama-3.2-3B-Instruct-GGUF','Llama-3.2-3B-Instruct-Q4_K_M.gguf','6c1a2b41161032677be168d354123594c0e6e67d2b9227c84f296ad037c728ff'))

def run(tag, server, shard):
    if tag not in PINS or shard not in ("0","1"):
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
        print("MOVE49", base64.b64encode(zlib.compress(json.dumps(payload).encode())).decode())
    finally:
        proc.terminate()
        proc.wait(timeout=15)


if __name__ == "__main__":
    run(*sys.argv[1:])

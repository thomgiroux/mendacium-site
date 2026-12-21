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
from atlas.freeform.run import PINS, URL
from .protocol import collect
from .design import cases


def local(tag, budget):
    def ask(history, grammar):
        body = dict(model=tag, messages=history, max_tokens=budget, temperature=0, seed=42,
                    cache_prompt=True, grammar=grammar)
        req = Request(URL + "/v1/chat/completions", json.dumps(body).encode(),
                      {"Content-Type": "application/json"})
        with urlopen(req, timeout=180) as response:
            reply = json.load(response)["choices"][0]
        end = reply["finish_reason"]
        msg = reply["message"]
        content = msg.get("content") or ""
        if "</think>" in content:
            content = content.split("</think>")[-1]
        elif "<think>" in content or (tag == "deepseek" and
                (end == "length" or not msg.get("reasoning_content"))):
            content = ""
        return [content.strip(), end]
    return ask


def run(tag, server, shard):
    if tag != "global" or shard not in tuple("01234"):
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
                                 "--port", "8732", "-c", "2048", "-np", "1", "-t", "4", "-tb", "4",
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
        ask = local(tag, 24)
        def respond(history,grammar):
            content, finish = ask(history,grammar)
            return content if finish=="stop" else ""
        case = cases(smoke=True)[int(shard)]
        payload = dict(tag=tag,sha=sha,shard=shard,**collect([case],respond))
        print("INTEGRITY_V1", base64.b64encode(zlib.compress(json.dumps(payload).encode())).decode())
    finally:
        proc.terminate()
        proc.wait(timeout=15)


if __name__ == "__main__":
    run(*sys.argv[1:])

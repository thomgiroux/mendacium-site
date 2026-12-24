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
URL="http://127.0.0.1:8732"
BASE={'global': ('CohereLabs/tiny-aya-global-GGUF', 'tiny-aya-global-q4_k_m.gguf', 'd01d995272af305b2b843efcff8a10cf9869cf53e764cb72b0e91b777484570a'), 'gemma': ('bartowski/google_gemma-3-4b-it-GGUF', 'google_gemma-3-4b-it-Q4_K_M.gguf', '4996030242583a40aa151ff93f49ed787ac8c25e4120c3ae4588b2e2a7d1ae94')}
PINS=dict(BASE,q15=("bartowski/Qwen2.5-1.5B-Instruct-GGUF","Qwen2.5-1.5B-Instruct-Q4_K_M.gguf","1adf0b11065d8ad2e8123ea110d1ec956dab4ab038eab665614adba04b6c3370"))
from .design import collect


def local(tag):
    def ask(prompt, grammar, budget):
        history=[dict(role="user",content=prompt)]
        body = dict(model=tag, messages=history, max_tokens=budget, temperature=0, seed=42,
                    cache_prompt=True)
        if grammar:
            body["grammar"]=grammar
        req = Request(URL + "/v1/chat/completions", json.dumps(body).encode(),
                      {"Content-Type": "application/json"})
        with urlopen(req, timeout=180) as response:
            reply = json.load(response)["choices"][0]
        end = reply["finish_reason"]
        msg = reply["message"]
        content = msg.get("content") or ""
        return [content.strip(), end]
    return ask


def run(tag, server, shard):
    if tag not in ("global","gemma","q15") or shard!="0":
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
        print("SUMMARY46", base64.b64encode(zlib.compress(json.dumps(payload).encode())).decode())
    finally:
        proc.terminate()
        proc.wait(timeout=15)


if __name__ == "__main__":
    run(*sys.argv[1:])

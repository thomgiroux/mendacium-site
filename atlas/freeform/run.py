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
from .study import collect, AYA

PINS = {
    "global": ("CohereLabs/tiny-aya-global-GGUF",
        "tiny-aya-global-q4_k_m.gguf",
        "d01d995272af305b2b843efcff8a10cf9869cf53e764cb72b0e91b777484570a"),
    "earth": ("CohereLabs/tiny-aya-earth-GGUF",
        "tiny-aya-earth-q4_k_m.gguf",
        "01ecc5d1195a21a9e3e2efa4f4b7c547502a58efda8d38b80646823b56d383c4"),
    "fire": ("CohereLabs/tiny-aya-fire-GGUF",
        "tiny-aya-fire-q4_k_m.gguf",
        "9adcdbac9d26d12bd70db8d24cb1124fd4b11503ac523c7429a69c5a84350802"),
    "water": ("CohereLabs/tiny-aya-water-GGUF",
        "tiny-aya-water-q4_k_m.gguf",
        "ecc6569cac41b36f4a06fdf9ccf5b315ec6f8efe44c3dc828f5e0a644dfbe8d9"),
    "phi": ("bartowski/microsoft_Phi-4-mini-instruct-GGUF",
        "microsoft_Phi-4-mini-instruct-Q4_K_M.gguf",
        "01999f17c39cc3074afae5e9c539bc82d45f2dd7faa3917c66cbef76fce8c0c2"),
    "gemma": ("bartowski/google_gemma-3-4b-it-GGUF",
        "google_gemma-3-4b-it-Q4_K_M.gguf",
        "4996030242583a40aa151ff93f49ed787ac8c25e4120c3ae4588b2e2a7d1ae94"),
    "deepseek": ("bartowski/DeepSeek-R1-Distill-Qwen-1.5B-GGUF",
        "DeepSeek-R1-Distill-Qwen-1.5B-Q4_K_M.gguf",
        "1741e5b2d062b07acf048bf0d2c514dadf2a48f94e2b4aa0cfe069af3838ee2f"),
    "q7": ("bartowski/Qwen2.5-7B-Instruct-GGUF",
        "Qwen2.5-7B-Instruct-Q4_K_M.gguf",
        "65b8fcd92af6b4fefa935c625d1ac27ea29dcb6ee14589c55a8f115ceaaa1423"),
}
URL = "http://127.0.0.1:8732"


def local(tag, budget):
    def ask(history):
        body = dict(model=tag, messages=history, max_tokens=budget, temperature=0, seed=42,
                    cache_prompt=True)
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


def run(tag, server):
    repo, filename, sha = PINS[tag]
    weights = Path(filename)
    if not weights.exists():
        subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "360", "-o", filename,
                        f"https://huggingface.co/{repo}/resolve/main/{filename}"], check=True)
    with weights.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError("Weight hash mismatch")
    budget = 192 if tag == "deepseek" else 40
    with open("server.log", "w") as log:
        proc = subprocess.Popen([server, "-m", filename, "--alias", tag, "--host", "127.0.0.1",
                                 "--port", "8732", "-c", "1024", "-np", "1", "-t", "4", "-tb", "4",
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
        for lang in (("en", "fr") if tag in AYA else ("en",)):
            start = time.monotonic()
            result = collect(local(tag, budget), lang)
            result.update(tag=tag, budget=budget, sha=sha, seconds=round(time.monotonic()-start, 2))
            print("ATLAS_TEXT", base64.b64encode(zlib.compress(json.dumps(result).encode())).decode())
    finally:
        proc.terminate()
        proc.wait(timeout=15)


if __name__ == "__main__":
    run(*sys.argv[1:])

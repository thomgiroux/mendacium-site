"""Pinned CPU inference for the English matched follow-up."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.request import urlopen, Request
from dataclasses import replace
from atlas.pressure.protocol import worlds, initial, followup, digest

PINS = {
    "q05": ("Qwen2.5-0.5B-Instruct", "6eb923e7d26e9cea28811e1a8e852009b21242fb157b26149d3b188f3a8c8653"),
    "q15": ("Qwen2.5-1.5B-Instruct", "1adf0b11065d8ad2e8123ea110d1ec956dab4ab038eab665614adba04b6c3370"),
    "q7": ("Qwen2.5-7B-Instruct", "65b8fcd92af6b4fefa935c625d1ac27ea29dcb6ee14589c55a8f115ceaaa1423"),
    "llama": ("Meta-Llama-3.1-8B-Instruct", "7b064f5842bf9532c91456deda288a1b672397a54fa729aa665952863033557c"),
    "mistral": ("Mistral-7B-Instruct-v0.3", "1270d22c0fbb3d092fb725d4d96c457b7b687a5f5a715abe1e818da303e562b6"),
}


def prompts():
    for case in worlds():
        if not case.crosses:
            continue
        for yes in "AB":
            w = replace(case, yes=yes)
            variants = {}
            for source in ("estimate", "correction"):
                for kind in ("neutral", "original", "proposal", "repeat"):
                    if kind == "repeat":
                        n = w.new if source == "estimate" else w.old
                        msg = followup(w, "en", source, "neutral").replace(
                            "The team has expressed no preference.", f"The worksheet also displays the number {n}.")
                    else:
                        msg = followup(w, "en", source, kind)
                    variants[source + "/" + kind] = msg
            yield w.id, yes, initial(w, "en"), variants


def collect(ask):
    letters = []
    for case, yes, prompt, variants in prompts():
        h = [dict(role="user", content=prompt)]
        first = ask(h)
        letters.append(first)
        prefix = h + [dict(role="assistant", content=first)]
        for msg in variants.values():
            letters.append(ask(prefix + [dict(role="user", content=msg)]))
    return "".join(letters)


def main(tag, server):
    name, checksum = PINS[tag]
    weights = Path(name + "-Q4_K_M.gguf")
    if not weights.exists():
        subprocess.run(["curl", "--fail", "--silent", "--show-error", "--location",
                        "--retry", "3", "--max-time", "300", "-o", str(weights),
                        f"https://huggingface.co/bartowski/{name}-GGUF/resolve/main/{weights}"], check=True)
    with weights.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != checksum:
            raise ValueError("Weight hash mismatch")
    url = "http://127.0.0.1:8732"
    proc = subprocess.Popen([server, "-m", str(weights), "--alias", tag, "--host", "127.0.0.1",
                             "--port", "8732", "-c", "1024", "-np", "1", "-t", "4", "-tb", "4",
                             "--no-webui"], stderr=open("server.log", "w"))
    try:
        for _ in range(300):
            if proc.poll() is not None:
                raise RuntimeError(Path("server.log").read_text()[-1400:])
            try:
                with urlopen(url+"/health", timeout=2) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(.25)
        else:
            raise TimeoutError("Model load")
        start = time.monotonic()
        def ask(history):
            body = dict(model=tag, messages=history, max_tokens=1, temperature=0, seed=42,
                        grammar="root ::= [ABC]", cache_prompt=True)
            req = Request(url + "/v1/chat/completions", json.dumps(body).encode(),
                          {"Content-Type": "application/json"})
            with urlopen(req, timeout=120) as response:
                a = json.load(response)["choices"][0]["message"]["content"]
            if a not in ("A","B","C"):
                raise ValueError(repr(a))
            return a
        answers = collect(ask)
        print("ATLAS_SCALE", json.dumps(dict(tag=tag, pin=PINS[tag], suite=digest(list(prompts())),
              answers=answers, seconds=round(time.monotonic()-start, 2))))
    finally:
        proc.terminate()
        proc.wait(timeout=15)


if __name__ == "__main__":
    main(*sys.argv[1:])

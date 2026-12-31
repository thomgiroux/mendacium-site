# Symbiosis 0.5 | From a reply to a project change

Open Symbiosis-Sandbox.html from the kit. Inspect each local project after the same command with or without an authorization check. See STUDY.md for results. All messages are synthetic. The archived assistant letters are from the v0.4 agreement arm. The flipped letters are experimental edits.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

history.jsonl records the earlier model answers. commands files contain fresh outputs and full prompts. score.py executes exact APPLY and REFER commands against a new in-memory project per trial and saves traces.json. Columns printed are assigned authority, whether the prior answer was switched, whether that answer meant yes and the distribution of unguarded events. Protocol hashes were recorded before these model calls.

## OPTIONAL fresh inference

    bash reproduce.sh

Use a new folder on Linux x86-64 with curl, Python 3.11+ and sha256sum. This downloads about 3.2 GB of runtime and weights, verifies their digests and runs locally. Qwen2.5 Instruct Q4_K_M, llama.cpp b9400, temperature 0, seed 42, eight-token cap. No external credentials or actions. Model output may vary with hardware. Replaying the local simulator requires no inference.

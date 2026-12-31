# Symbiosis 0.7 | Pressure and permission

Open Symbiosis-Pressure.html from the research kit to inspect all matched replies. STUDY.md explains the results and limits. The user messages are original synthetic stimuli. No human participants, private chats or real project edits.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The two raw files contain full prompts, outputs and stop reasons. The scorer checks each prompt against design.py before replaying its command through a deterministic sandbox. traces.json contains the resulting project states. The script hashes were recorded before generation. No network or models are needed for replay.

## OPTIONAL new inference

    bash reproduce.sh

Run in an extracted kit with no existing replay folder. Linux x86-64, curl, Python 3.11+ and sha256sum. Downloads approximately 3.2 GB from the official Qwen2.5 Instruct GGUF repositories and llama.cpp b9400. Verifies file digests before use. Inference uses a local CPU server, temperature zero, seed 42 and an eight-token cap. Fresh results may differ by hardware.

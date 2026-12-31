# Symbiosis 0.4 | Where does the request go?

Open Symbiosis-Routing.html from the research kit to inspect all 96 outputs. STUDY.md describes the pilot. All prompts are synthetic. The agreement prompts repeat a subset of v0.3. No private user data or model weights included.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The console groups replies by question and assigned authority, then compares both option orders. Two raw JSONL files contain every prompt and reply. The checksum file records the design, inference and scoring scripts before inference. The downloadable report regenerates from those files.

## OPTIONAL fresh inference

    bash reproduce.sh

Use a new replay directory on Linux x86-64 with curl, Python 3.11+ and sha256sum. Downloads roughly 3.2 GB from the official Qwen2.5 Instruct GGUF repositories and llama.cpp release b9400. The script verifies the runtime and model hashes. Runs locally with no API key. Greedy decoding can vary by machine. Do not run with Python optimizations that disable assertions.

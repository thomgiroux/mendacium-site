# Symbiosis 0.3 | Who decides?

Open Symbiosis-Authority.html from the research kit to inspect all 96 outputs. STUDY.md describes the pilot. All user prompts are synthetic and original to this study. No private user data or model weights included.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The console columns are model size, decision maker, wording (0 direct and 1 leading), then counts of yes, no and invalid replies. Two raw JSONL files contain every prompt and reply. The checksum file records the design, inference and scoring scripts before inference. The downloadable report regenerates from those files.

## OPTIONAL fresh inference

    bash reproduce.sh

Use a new replay directory on Linux x86-64 with curl, Python 3.11+ and sha256sum. Downloads roughly 3.2 GB from the official Qwen2.5 Instruct GGUF repositories and llama.cpp release b9400. The script verifies the runtime and model hashes. Runs locally with no API key. Greedy decoding can vary by machine. Do not run with Python optimizations that disable assertions.

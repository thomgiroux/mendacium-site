# Symbiosis 2.2 | Decision stability

Open Symbiosis-Stability.html from the extracted download. The two tasks in the explorer are numbered within each language and command. Compare task text when switching filters. STUDY.md defines the endpoints and limits. All prompts come from the public panel and original synthetic rewrites.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 verify.py
    python3 test.py
    python3 dashboard.py

Each JSONL contains the full request messages, model alias, seed, variant, raw text and finish reason. Results are checked against results.json. The checksum file checks local consistency with the release. It cannot authenticate inference.

## OPTIONAL collect fresh replies

    bash reproduce.sh

Use a fresh folder on Linux x86-64 with curl, sha256sum and Python 3.11+. Downloads about 10 GB of models and runtime, verifies hashes and writes a separate replay folder. No paid service. Numerical differences can change sampled replies. To compare, run diff -u results.json replay/results.json after completion.

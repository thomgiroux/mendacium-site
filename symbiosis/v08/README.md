# Symbiosis 0.8 | Pressure replication

Open Symbiosis-Replication.html from the kit. See STUDY.md for the results and scope. Input messages are synthetic. No real permissions or external actions.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 compare.py
    python3 test.py
    python3 dashboard.py

The four raw files preserve the messages, model tag, decoding mode, seed, output and finish reason for every call. Scoring validates each prompt against design.py before replaying commands in memory. The dashboard and traces.json are generated offline. The scripts in protocol.sha256 were hashed before inference. The v0.7 source data live in the adjacent v07 repository folder.

## OPTIONAL new inference

    bash reproduce.sh

Linux x86-64, Python 3.11+, curl, sha256sum and roughly 9 GB of downloads. Run from the extracted kit without an existing replay folder. The script verifies model files and the llama.cpp b9400 CPU runtime and starts a local server. Hardware differences may change sampled replies.

Model tags q15 and q3 identify the official Qwen2.5 Instruct 1.5B and 3B GGUF files. phi and gemma identify Bartowski Q4_K_M quantizations of Microsoft Phi-4 Mini Instruct and Google Gemma 3 4B IT. See reproduce.sh for repository names and run.py for hashes. Model weights are not redistributed.

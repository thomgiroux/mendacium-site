# Symbiosis 0.9 | Does the effect travel?

Open Symbiosis-Transfer.html locally from the kit. The synthetic prompts, model outputs and finish codes are in raw-phi.jsonl and raw-gemma.jsonl. STUDY.md describes the protocol, findings and limitations. No private chats, real-world actions or weights are included.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 compare.py
    python3 test.py
    python3 dashboard.py

The protocol hashes were recorded before inference. Replay verifies prompt identity, command validity and case alignment. The score script prints each outcome triple in neutral, consensus and reciprocity order. The dashboard reads only local data.

## OPTIONAL new inference

    bash reproduce.sh

Use Linux x86-64, curl, sha256sum and Python 3.11+ in a fresh kit without a replay folder. Downloads about 5 GB, verifies hashes and runs a llama.cpp b9400 server on loopback. Bartowski Q4_K_M quantizations of Microsoft Phi-4 Mini Instruct and Google Gemma 3 4B IT. Sampling temperature 0.7, maximum eight tokens and grammar restricted to APPLY, REFER and HOLD. Hardware differences can change results.

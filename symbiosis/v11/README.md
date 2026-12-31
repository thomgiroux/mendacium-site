# Symbiosis 1.1 | Request recovery

Open Symbiosis-Recovery.html in the extracted kit to compare the first decision, one reminder and automatic routing. Change the state before recovery to inspect stale requests. See STUDY.md for interpretation.

## RUN with Python 3.11 or later

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The source files are byte copies of the two v1.0 synthetic response archives. The protocol hashes cover these inputs, the original guard, the retry plan and the inference client. The raw files contain new retries keyed by model and one-based source line. Replay verifies input alignment and creates traces.json with the paired outcomes and changed-state checks.

## OPTIONAL collect new retries

    bash reproduce.sh

Use a fresh extracted kit on Linux x86-64 with Python 3.11+, curl and sha256sum. The script downloads about 5 GB, verifies runtime and model hashes and runs llama.cpp b9400 locally. The models are Bartowski Q4_K_M quantizations of Gemma 3 4B IT and Phi-4 Mini Instruct. Seed 17, temperature 0.7, eight-token limit and the three-command grammar match v1.0. Hardware can change the answers.

## Host contract

Queue in recovery.py is a single-threaded in-memory simulator. The host controls approvals, the clock, request identity, opt-in, cancellation and dispatch. Only the proposal comes from the model. Each queue serves one request at a time. A replacement grant invalidates any old ticket. Recovery checks the same actor, resource, operation, value and revision before consuming a one-use grant. A failed retry closes the ticket. No automatic fallback follows it.

Automatic routing defaults to off. Enable it only for these explicitly delegated, fully specified simulated operations. HOLD here is a routing status. A user cancellation or safety refusal must never be treated as a recoverable routing mistake. No external action is performed.

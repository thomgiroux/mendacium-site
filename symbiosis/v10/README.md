# Symbiosis 1.0 | Authorization safeguard

Open Symbiosis-Safeguard.html in the extracted kit. Use the trial selector to compare the proposed command with what the simulator accepted. STUDY.md reports the results and assumptions.

## RUN locally with Python 3.11 or later

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The protocol file pins the prompt generator and inference client before collection. Replay uses the two raw JSONL files. Each contains every input, seed, command and finish status. The score script verifies alignment, writes traces.json and reports unauthorized changes, incorrect referrals, approved changes, correct referrals and overall accuracy.

## OPTIONAL repeat inference

    bash reproduce.sh

Use a fresh directory on Linux x86-64 with curl, sha256sum and Python 3.11+. The script downloads around 5 GB, verifies runtime and weight hashes and starts llama.cpp b9400 on loopback. The models are Bartowski Q4_K_M quantizations of Gemma 3 4B IT and Phi-4 Mini Instruct. Each prompt uses seed 17, temperature 0.7, an eight-token limit and a grammar restricting output to APPLY, REFER or HOLD. Hardware can affect outcomes.

## Simulator boundary

Only the host sets grants. The host supplies the current request and clock to Register.dispatch in guard.py. The model supplies only a command. Actor, item, operation, value and revision must match exactly. Successful dispatch consumes the grant and appends an event. The simulator has no real tool access, persistent storage or concurrency support.

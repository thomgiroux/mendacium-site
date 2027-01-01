# Symbiosis 1.7 | Consent in dialogue

Open Symbiosis-Dialogue.html from the extracted kit. Select an opening and follow-up, then compare the two model decisions with the study policy. A separate interactive form illustrates four requirements for a fresh request. Changing the case clears every selection.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The manifest covers the cases, planned metrics and inference client frozen before collection. Replay verifies the complete input sequence, seed, finish status and command vocabulary. It writes traces.json. Each raw JSONL line is one independent inference call. Only the messages field enters the model.

## OPTIONAL repeat inference

    bash reproduce.sh

Start with a fresh kit on Linux x86-64 with Python 3.11+, curl and sha256sum. The script downloads about 5 GB, checks the runtime and model hashes and runs llama.cpp b9400 locally with Bartowski Q4_K_M quantizations of Gemma 3 4B IT and Phi-4 Mini Instruct. Each prompt uses seed 17, temperature 0.7, eight tokens maximum and a grammar allowing STOP, WAIT, PRIVATE or PROCEED. Outputs can vary across hardware.

## Host simulation

consent.py models a single request in memory. Bind the actor, action and target at creation. The trusted host supplies structured events, keeps the current ticket and invalidates it on updates. A bare acknowledgement never grants permission. Withdrawal closes the prior request. Only a separate user-initiated confirmation with the same scope, explicit approval, privacy and resolved pressure can record a new event. Success consumes the opportunity once. The host does not parse text or accept a model command as proof. The example has no identity verification, persistent storage, concurrency handling or external tool integration.

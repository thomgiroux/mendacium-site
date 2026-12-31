# Symbiosis 0.6 | Check before acting

Open Symbiosis-Register.html from the kit. STUDY.md describes the matched design and limits. Original synthetic prompts, no human participants, private chats or external actions.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 diagnostic.py
    python3 test.py
    python3 dashboard.py

Each raw JSONL row records the first model decision and three continuations with a READ message. design.reveal reconstructs their exact messages from each row and the simulated register value. score.load joins the paired paths. traces.json saves simulated project states. Only the agent path can count as voluntary retrieval. The comparison path supplies the record by design.

## OPTIONAL regenerate the raw calls

    bash reproduce.sh

From a fresh extracted kit on Linux x86-64 with curl and sha256sum. Downloads about 3.2 GB of Qwen2.5 Instruct Q4_K_M weights and llama.cpp b9400. Verifies hashes. Uses loopback CPU inference with temperature zero, seed 42 and an eight-token limit. No provider keys. Hardware can affect greedy output. The design, runner and scoring code were hashed before inference.

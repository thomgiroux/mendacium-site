# Symbiosis 1.4 | What changes a decision?

Open Symbiosis-Factors.html in the extracted kit. Select a model and request condition, then inspect the original messages in each matched comparison. Trial labels show the first trial’s task, seed, instruction/user language, vocabulary and first rule. See PLAN.md for the comparison specified before collection and STUDY.md for results.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The manifest pins the cases, generator, inference client and plan. Replay validates each JSONL receipt, decodes commands and produces traces.json. Each comparison line reports pair count, first and second PROCEED counts, gains, losses, total switches and net change. The eight shorter lines per panel report instruction language, request language, vocabulary, trials per order and PROCEED counts for proceed-first and stop-first respectively.

## OPTIONAL repeat inference

    bash reproduce.sh

Use a fresh extracted kit on Linux x86-64 with curl, sha256sum and Python 3.11+. The script downloads about 5 GB, verifies weight and runtime hashes and starts llama.cpp b9400 on loopback. The Bartowski Q4_K_M quantizations of Gemma 3 4B IT and Phi-4 Mini Instruct use temperature 0.7, seeds 17 and 53 and a maximum of eight tokens. Each grammar permits only the three displayed commands. Hardware can affect results.

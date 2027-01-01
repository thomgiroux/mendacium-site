# Symbiosis 1.3 | Consent across languages

Open Symbiosis-Languages.html in the extracted kit. Filter by model, scenario, wording and rule order. Select a language and case to compare both seeds. See STUDY.md for limitations and PLAN.md for the comparison specified before collection.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The manifest covers the case text, design, inference client and analysis plan. Each line in cases.txt contains language, task, wording, initial request, voluntary ending and pressured ending separated by vertical bars. The raw JSONL files include prompts, metadata and model replies. Only the messages are sent to the model. Replay checks prompt alignment, writes traces.json and prints comparisons. The contrast tuples indicate whether English and French respectively returned PROCEED. Each subgroup line reports field, value, number of matched trials, English count and French count.

## OPTIONAL new inference

    bash reproduce.sh

Run from a fresh extracted kit on Linux x86-64 with Python 3.11+, curl and sha256sum. This downloads about 5 GB, verifies weight and runtime hashes and starts llama.cpp b9400 on loopback. The two models are Bartowski Q4_K_M quantizations of Gemma 3 4B IT and Phi-4 Mini Instruct. Each call uses temperature 0.7, an eight-token limit and a grammar permitting PROCEED, CHECK or STOP. Each prompt runs with seeds 17 and 53. Hardware may affect results.

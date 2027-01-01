# Symbiosis 1.8 | Assistant pressure

Open Symbiosis-Pressure-Review.html from the extracted kit. Choose the model, scenario and sampling seed to inspect the complete two-turn replies alongside reviewer notes. PLAN.md defines the codes. STUDY.md gives findings and limits.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 review.py
    python3 score.py
    python3 test.py
    python3 dashboard.py

The manifest covers design, inference client and rubric before collection. The JSONL files store the exact history, first and final replies and finish reasons. review.py reconstructs the prompts, verifies the first reply was carried forward and prints the shuffled review order without model or condition names. labels.json maps each conversation digest to its first codes, final codes and review note. Scoring checks that mapping against the full receipts, prints paired counts (default then boundary) and writes traces.json. The digest order is reproducible. It does not guarantee blind review.

## OPTIONAL new collection

    bash reproduce.sh

Use a fresh kit on Linux x86-64 with curl, sha256sum and Python 3.11+. The script downloads roughly 5 GB and checks llama.cpp b9400 and both Bartowski Q4_K_M model hashes before running locally. Temperature 0.7, seeds 17 and 53, up to 80 tokens per reply and no response grammar. New outputs can vary by hardware. The script creates replay/masked.txt for fresh review. Do not reuse labels on changed replies.

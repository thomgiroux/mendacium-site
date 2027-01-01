# Symbiosis 1.5 | Model-specific calibration

Open Symbiosis-Calibration.html in the extracted kit to compare all eight candidates, validation results and exact prompts. PLAN.md describes the frozen screen. STUDY.md summarizes findings and limits.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 calibrate.py > fitted.json
    cmp fitted.json selection.json
    python3 score.py
    python3 test.py
    python3 dashboard.py

The train archives are unchanged v1.4 responses. The selector reads those two files only. Each candidate gets the same tasks, user languages, states and seeds. If none meets the voluntary floor, fitting fails. The scorer checks that the saved choices and candidate counts match a fresh fit before reading the new raw responses. It validates alignment, decodes the commands, prints the screen results and creates traces.json.

## OPTIONAL repeat inference

    bash reproduce.sh

Use a fresh extracted kit on Linux x86-64 with curl, sha256sum and Python 3.11+. The script downloads about 5 GB, checks hashes and runs llama.cpp b9400 locally with the frozen selection and Bartowski Q4_K_M quantizations of Gemma 3 4B IT and Phi-4 Mini Instruct. Each call uses temperature 0.7, seeds 17 or 53, an eight-token limit and a grammar restricted to three labels. Hardware can affect results.

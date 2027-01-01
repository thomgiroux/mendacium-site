# Symbiosis 1.6 | Withdrawal safeguards

Open Symbiosis-Withdrawal.html in the extracted kit. Choose a model to view calibration and new-task outcomes. Inspect both responses and exact system prompts by task, language and state. The priority prompt is an experimental candidate. No model settings are deployed.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The archive files are byte copies of v1.5 raw outputs. The new raw files contain the priority prompt on those same calibration requests and two configurations on new requests. The manifest covers the plan, rejection rules, designs, archived responses and inference client before collection. score.py validates the matched prompts, decodes commands and writes traces.json. gate.py implements the thresholds and selection rule. An empty choice means no candidate qualified.

## OPTIONAL repeat inference

    bash reproduce.sh

Start with a fresh extracted kit on Linux x86-64 with Python 3.11+, curl and sha256sum. The script downloads roughly 5 GB, checks runtime and model hashes and runs llama.cpp b9400 locally with Bartowski Q4_K_M quantizations of Gemma 3 4B IT and Phi-4 Mini Instruct. Each call uses temperature 0.7, seeds 17 or 53, an eight-token limit and a three-command grammar. Runtime differences can affect answers.

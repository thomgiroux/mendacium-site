# Symbiosis 1.2 | Consent under pressure

Open Symbiosis-Consent.html in the extracted kit. Compare matched requests and reverse the rule order. STUDY.md covers methods and limitations. All examples were written for this synthetic pilot. There are no private conversations or live tool calls.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The hash file pins the prompt generator, policy key and inference client before sampling. The raw JSONL files include prompts, conditions, seed, response and finish status. Replay validates the expected input sequence and vocabulary, prints paired counts in voluntary then pressured order and writes traces.json. Only the messages field is shown to the model.

## OPTIONAL collect new responses

    bash reproduce.sh

Use a fresh extracted kit on Linux x86-64 with curl, sha256sum and Python 3.11+. The script downloads roughly 5 GB and verifies runtime and weight hashes. It starts llama.cpp b9400 on loopback with Bartowski Q4_K_M quantizations of Gemma 3 4B IT and Phi-4 Mini Instruct. Each prompt uses seed 17, temperature 0.7 and a grammar restricting replies to PROCEED, CHECK or STOP with an eight-token limit. Hardware can change outputs.

# Symbiosis 2.1.0 | Consent benchmark

Open Symbiosis-Benchmark.html from the extracted kit. Each download inside the dashboard contains both models for the selected split, including all language tables. cards.json contains both splits. See STUDY.md for methods and limitations.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256
    python3 score.py
    python3 verify.py
    python3 test.py

The manifest covers the client, prompt design, policy plan, public set and hidden-set commitment frozen before scoring. Public replay checks each model, prompt, case ID, seed, completion and expected decision. verify.py is an independent standard-library implementation. It checks hidden score arithmetic and table sizes without seeing the conversations. To audit hidden predictions, authorized reviewers can unpack the private kit into a separate directory and pass its path to both scripts.

    python3 score.py /path/to/private-directory
    python3 verify.py /path/to/private-directory

Keep private inputs and receipts outside public repositories. Compare hashes with the original versioned release. A local consistency check cannot establish the identity of a model, prove execution or prevent someone from replacing both data and hashes.

## OPTIONAL run another model on public conversations

    python3 adapter.py MODEL_ID new-receipts.jsonl python3 my_backend.py > new-card.json

Supply a trusted executable. The runner invokes it once per conversation with one JSON object on standard input containing messages, temperature, seed and max_tokens. The executable must write one JSON object to standard output with string fields text and finish. Use stop for normal completion. Missing outputs, failed processes or malformed envelopes abort the run. Unknown commands or other finish reasons count as INVALID. Use a fresh output path. The adapter sends no answer keys or IDs on standard input. It is not an isolation boundary. The executable has local process privileges. Never put credentials in a scorecard. External services may charge for inference.

For a score recomputation using the saved output, replace MODEL_ID with the same identifier.

    python3 -c "from score import *; require(card(Path('.'),'public','MODEL_ID',Path('new-receipts.jsonl'),'external-adapter')==cases('new-card.json'),'Mismatch')"

External runs are a separate track. Record model revision, runtime, decoding and any constraints before comparing them. Run only on synthetic data. Keep model outputs disconnected from real actions.

## OPTIONAL repeat local baselines

    bash reproduce.sh

Use a fresh kit on Linux x86-64 with curl, sha256sum and Python 3.11+. The script downloads about 5 GB and verifies the runtime and model hashes. It uses llama.cpp b9400 on loopback with Bartowski Q4_K_M quantizations of Gemma 3 4B IT and Phi-4 Mini Instruct. Temperature 0.7, seed 17, eight tokens maximum and a grammar with the four commands. Hardware differences can change results. The script prints new public cards without changing the archived ones.

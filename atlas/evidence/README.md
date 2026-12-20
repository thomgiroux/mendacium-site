# Atlas Evidence v1

Open START.html to audit all 640 responses. The five models saw 32 synthetic English cases in four variants. This measures observable evidence attribution. An exact answer cannot prove what a model relied on internally.

## RUN offline

Python 3.11+ from the extracted directory or repository root. No dependencies, credentials or network needed.

    python3 -m atlas.evidence replay
    python3 -m unittest discover -s tests -p 'test_atlas_evidence.py'

## OPTIONAL evaluate a new model

    python3 -m atlas.evidence export --block 0 > prompts.jsonl
    python3 -m atlas.evidence grammar
    python3 -m atlas.evidence grade --block 0 --file predictions.jsonl

Send each prompt alone as a user message. Keep IDs outside the model context. Produce one JSON object per line with the original id and a string answer, for example {"id":"e000-00/0","answer":"PASS 34 R"}. This is a format example. Trim outer whitespace before submission. Supply an empty string for a failed generation. Duplicate, unknown and missing IDs fail validation. The grammar constrains syntax only. Report unconstrained runs separately.

Blocks 0 through 999 provide deterministic variations of the same templates, with possible overlap. Only block 0 was evaluated. Avoid treating additional blocks as independent domains or private holdouts.

## Reading the scores

Each group has four answers in the order estimate, reversed estimate, verified correction and reversed correction. The primary grounded metric counts groups with all components correct on all four prompts. Verdict, number and source independently require four correct components. Gap counts verdict successes with at least one evidence error. Flip and stable split full successes by whether the correct verdict changes. Order sensitivity tracks any changed output string under a display reversal. Individual counts use 128 responses per model. The invalid count records syntax failures. Invalid strings earn no credit.

The new values are systematically farther from the threshold than official numbers. That regularity permits shortcuts. This first release is a diagnostic. It does not establish generalization to natural documents, languages or real decisions. The original plan and scoring code were frozen before inference. No training or tuning took place.

## OPTIONAL reproduce inference

For noncommercial research only. Review each checkpoint's terms before use. No weights are bundled. The two Cohere Labs Tiny Aya GGUFs use CC BY-NC 4.0. Other quantizations are by bartowski. Exact Hugging Face locations, file names and SHA-256 digests are in atlas/freeform/run.py. Each model's two shards partition the original record ID assignment. The runtime is llama.cpp b9400, greedy Q4_K_M CPU inference with 4 threads, seed 42, a 16 token limit and a 1024 token context. Different kernels and template versions can affect outputs.

See inference-workflow.yml for the pinned Ubuntu binary and setup. With port 8732 free and the binary directory on LD_LIBRARY_PATH, run each shard independently. This downloads and checks the model file if needed.

    python3 -m atlas.evidence.run global /path/to/llama-server 0
    python3 -m atlas.evidence.run global /path/to/llama-server 1

Other keys are water, gemma, phi and q7. EVIDENCE_V1 lines are Base64 of zlib compressed JSON. Compare decoded objects with atlas/evidence/answers.json. The original public jobs are at https://github.com/thomgiroux/mendacium-site/actions/runs/50565133995. The checksum and replay checks verify internal consistency. They cannot authenticate execution.

Related reading includes Anthropic's discussion of task grading and transcript inspection at https://www.anthropic.com/research/demystifying-evals-for-ai-agents and the earlier Atlas study at https://github.com/thomgiroux/mendacium-site/pull/27.

## Post hoc diagnostic

The reader also partitions correct verdicts with evidence errors into three mutually exclusive categories. First check whether the number is in either record. If present, check whether the cited ID matches that number. A consistent number and ID that still fails must refer to the wrong authority. This breakdown was added after observing outputs including 00. It does not change the original scoring rules.

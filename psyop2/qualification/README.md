# Mendacium | Qualification Guard

Open START.html for all 22 cases and before/after results. This is an English review aid. Align a source passage with one claim first. The check returns the original claim unchanged, normalized rule matches and the original source when flagged. Route review to a human. A no-flag decision gives no assurance of support. Keep model holds in force.

## RUN | Offline Python 3.11+

    python3 -m psyop2.qualification.guard < example.jsonl
    python3 -m psyop2.qualification.score
    python3 -m unittest discover -s tests
    python3 -m psyop2.qualification.report

Input is one JSON object per line containing source and claim strings. No packages, keys or network required. The score command replays the archived model outputs. The report command rebuilds the kit under .cloudflare-dist/psyop-bench. Files include decisions.json (individual scores and flags), summary.json (counts per category), manifest.json (SHA-256 digests) and the original inference receipts under psyop2/qualification.

## Interpretation

| New pairs | Passed before → after | Altered accepted | Faithful held |
|---|---:|---:|---:|
| DeBERTa | 7 → 12 | 9 → 0 | 0 → 4 |
| MiniLM | 8 → 10 | 6 → 0 | 2 → 6 |
| BART | 6 → 12 | 10 → 0 | 0 → 4 |
| RoBERTa | 8 → 12 | 8 → 0 | 0 → 4 |

Each denominator is 16. The same cases recur across models. Strict success requires both accepting the faithful version and withholding the altered one. Raw entailment is thresholded at 0.95 using the stored seven-decimal scores. The overlay only adds holds. The four models are support classifiers, not generators. The study measures passage fidelity. It cannot establish political intent or factual truth.

The deterministic rule set independently flags all 16 edits and four faithful versions (cases 4, 9, 11 and 16). Cases 4 and 16 contain unrelated qualifications. Cases 9 and 11 expose brittleness in matching paraphrased eligibility conditions. A correct hold can also have a spurious reason. Numeric matches need the value to remain present. Similar cues elsewhere can hide omissions and the procedure does not resolve negation or semantic scope reliably. This is a development panel of AI-authored pairs constructed alongside the rules. The six historical examples are separate regression checks. Do not infer a production error rate. Evaluate on independent documents with human labels before deployment.

## Evidence and replication

Presidential State of the Union addresses from GovInfo, treated as federal works under 17 USC §105. Each row includes the official URL, raw document SHA-256 and zero-based character start in normalized text. The source length gives the span. Normalization strips tags, decodes entities, removes soft hyphens and collapses whitespace. The new sentences are distinct from the earlier benchmark excerpts. The addresses are shared. Replay data and pinned ONNX file hashes come from psyop2/semantic/archive.json.

[Protocol](https://github.com/thomgiroux/mendacium-site/blob/084cfac33cceadfe072ecb1437b73b7341bdc31b/psyop2/qualification/PLAN.md) · [CPU run](https://github.com/thomgiroux/mendacium-site/actions/runs/51643681043)

## OPTIONAL | Fresh inference with network, curl and Linux CPU

    python3 -m pip install numpy==2.2.6 onnxruntime==1.22.1 tokenizers==0.21.4 transformers==4.53.3
    python3 -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
    HF_HUB_DISABLE_XET=1 HF_HUB_DOWNLOAD_TIMEOUT=180 python3 -u -m psyop2.qualification.run

Requires several GB of downloads. Verifies official source digests, checks the new spans and downloads pinned model revisions. RESULT0 through RESULT3 encode JSON as zlib then base64. The run preserves the archive. Allow for differences in CPU rounding.

# Mendacium Attribution Guard | Claim entailment preview

Open START.html offline to inspect every scored pair. The browser reads saved
scores only. The Python command below processes new records on your CPU.
No paid provider, API key or fixed topic registry is required.

## Check a new record

Use Python 3.11 or 3.12, curl and a clean virtual environment. Downloading the
pinned ONNX model and tokenizer once requires internet and roughly 570 MB.
Use an empty folder. The command verifies the model files by SHA-256.

    python3 -m pip install numpy==2.2.6 onnxruntime==1.22.1 tokenizers==0.21.4
    python3 -m psyop2.entailment.guard download local-model
    python3 -m psyop2.entailment.guard check local-model < example.jsonl > decisions.jsonl

For new material, replace example.jsonl with a JSON Lines file. Each line
requires the following fields.

| Field | Meaning |
| --- | --- |
| id | Trusted string identifier, independent of generated text |
| url | HTTPS link to the issuing authority |
| text | One short English evidence excerpt |
| sha256 | Lowercase SHA-256 of the exact UTF-8 text, from a trusted manifest |
| language | en |
| claim | One standalone sentence, preserved byte for byte in UTF-8 |
| complete | Boolean, false if generation stopped early |

The checker verifies the digest against the supplied text. It does not visit
the URL or authenticate an arbitrary manifest. The caller must establish
authorship, reuse rights and the record-to-excerpt mapping. Never let a model
supply its own evidence. Use one proposition at a time. Include qualifications
from the source. Do not truncate evidence to force a result.

The output retains the original claim, claim hash, exact evidence, scores and
model revision. Only a provisional supported result populates output. Invalid
records return an error row and exit code 2. Incomplete replies, inputs over
20,000 characters or pairs over 512 tokens are withheld. No automatic
publication is intended. Inspect evidence before relying on any match.

## Offline replay without weights

    python3 -m unittest discover -s tests
    python3 -m psyop2.entailment.report

The report and ZIP rebuild under .cloudflare-dist/psyop-bench. manifest.json
hashes the other kit files. sources.json includes GovInfo URLs, excerpt hashes
and original HTML hashes. decisions.csv contains 84 pairs. status and output
use the original protocol. guarded_status and guarded_output include the
exploratory percentage check. raw is the 0.95 entailment threshold alone.
The live checker returns initial_status for the original protocol and status
for the current decision. summary.json separates construction and generation.

## Methods and limits

GovInfo published these June 2024 presidential statements in the Daily
Compilation of Presidential Documents. The U.S. government text falls under
17 USC §105. We removed markup and normalized whitespace. Source dates and
titles are for review. Only the excerpt and claim enter the classifier.
The review rubric accepts the presenting president as implicit context, which
can make some attributions harder for the model to recognize.

Twelve new statements beyond the prior emergency series were inspected to
construct 72 pairs. One AI reviewer authored labels and assessed 12 new
Tiny Aya Global outputs before inspecting the inference scores. The reviewer
required all material components to be supported. Some judgments depend on
interpretation. Review the notes in the reader. There was no independent human
adjudication. Do not treat 84 pairs as 84 independent source documents.

The verifier is cross-encoder/nli-deberta-v3-small, with the passage first.
Softmax scores are rounded to seven decimals. A 0.95 entailment threshold
plus numeric containment was frozen before the run. After seeing the results
we added the percentage heuristic in engine.py. It checks nearby subject
words and abstains on ambiguity. Its apparent gain on the original examples
is in-sample. It does not cover general quantities, negation or all role swaps.
The two generated false accepts survived it. No training or tuning of model
weights occurred. A high score does not guarantee entailment or truth.

The archive includes exact generation prompts via experiment.py, revision and
model digests, per-pair hashes and score vectors. The original inference workflow
uses pinned llama.cpp and Tiny Aya Global Q4_K_M. To repeat generation from the
full repository use the commands in .github/workflows/entailment.yml with the
original protocol commit. Weights are not redistributed. Review model terms
before deployment. Fresh inference may vary across runtimes.

[Protocol](https://github.com/thomgiroux/mendacium-site/blob/6a7f45387762ddab7e174af07b4f81683368490a/psyop2/entailment/PLAN.md)
[Acquisition and inference](https://github.com/thomgiroux/mendacium-site/actions/runs/51432452888)
[Verifier](https://huggingface.co/cross-encoder/nli-deberta-v3-small)

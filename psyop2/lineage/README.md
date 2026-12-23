# Shared sources | PSYOP-Bench research preview

Which reports warrant a closer look at their sources? Open START.html offline
to inspect the experiment and rank short passages locally. The browser uses
character overlap only on user text. The original experiment also used a
multilingual encoder. It never submits your input to an API.

A link is a review lead. Check attribution, publication times, exact quotations,
source documents and corrections. Similarity cannot tell whether two reporters
independently read the same document. It cannot identify a coordinator or
prove copying. Do not use rankings as authenticated bylines in Origin Check.

## Quick start

Python 3.11 or 3.12 from the extracted folder. The replay and basic ranker
require only the standard library. Input is one passage per nonempty line.

~~~sh
python3 -m psyop2.lineage --input example.txt
python3 -m psyop2.lineage
python3 -m unittest discover -s tests -p 'test_lineage.py'
python3 -m psyop2.lineage.package
~~~

The ranker returns one-based line numbers, similarity, shared digit strings
and an indicator for different nonempty digit sets. Paste text on the same
topic, in comparable passages. The Python tool handles 2–100 passages. The
browser handles up to 50 with a 60,000-character total limit. Browser text
normalization uses Unicode lowercase, Python uses casefold. They can differ
on some characters. IDF is calculated per batch, so scores are relative.
Thresholds fitted on the pilot do not apply to an arbitrary new batch.

### Optional semantic scoring

Only the initial installation and separate model download require internet.
Download to a new directory. Weight and tokenizer digests are checked against
the experiment receipt before local inference. After setup, the final command
works offline. No user passages are used for the download.

~~~sh
python3 -m pip install numpy==2.2.6 onnxruntime==1.22.1 tokenizers==0.21.4
python3 -m psyop2.lineage --download local-model
python3 -m psyop2.lineage --model local-model --input example.txt
~~~

The semantic model is sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2.
We use its ONNX graph, tokenize up to 128 tokens, mask padding, mean pool and
normalize. Long inputs are truncated in the encoder. Use short passages.
Scores are not probabilities. No model weights are included. Observe the
separate model terms. Noncommercial research only.

## Frozen plan and evidence

See psyop2/lineage/PLAN.md. The 12 fictional topic families take inspiration
from the policy areas of the prior official headings, in registry order. No
political quote, numerical claim or reported event in the prompts is a real
source record. There are no real publishers or unlabeled news excerpts here.
The only model inputs are the prompts produced by design.py. The template
requests paraphrases without source labels. Output fidelity, actual language
and successful removal of attribution are not independently certified.

Tiny Aya Global and Phi-4-mini-instruct (Q4_K_M, CPU, llama.cpp b9400, seed 42,
72 tokens, greedy) each rewrote 48 briefs in English and French. Each Tiny Aya
query has four Phi candidates with the same political position. Candidates
A and D reorder the same facts. B shares one detail with A and D and another
with C. C shares neither supporting detail with A or D. Different inputs are
distractors, not proof of independent authorship. A/D is a deliberately
dependent, near-equivalent pair. Even the A/C and D/C variants share a thesis
and construction process. There is no measured real-news false-positive rate.

Topics 0–3 set the thresholds. Topics 4–11 test the detector on 128 searches
and 512 pairs. Each test brief is reused across languages. The results are
descriptive. They should not be treated as independent samples or a production
safety guarantee. Top-one credit is divided among tied best candidates.
The relaxed endpoint accepts both A and D for either query. Its chance level
is 37.5% compared with 25% for exact source text. This is a four-way ranking
with the correct input always present, not an open-world attribution test.

| Method | Exact top one | Relaxed | True flags | Other inputs flagged |
| --- | --- | --- | --- | --- |
| Trigram TF-IDF | 77/128 | 96/128 | 14/128 | 19/384 |
| Multilingual MiniLM | 80/128 | 103/128 | 22/128 | 21/384 |
| Combined | 93/128 | 118/128 | 38/128 | 41/384 |

The fixed combined score weights cosine similarity 60% and lexical cosine 40%,
subtracting 0.25 for incompatible nonempty sets of digits. This heuristic
cannot resolve unit changes, written numbers or corrections. It can match
passages that disagree about what the numbers mean. Lexical IDF is computed
separately on both splits, using the unlabeled texts in each split. Same-
and cross-language slices use the full split scores. The 10% false flag
constraint applied only in development. On evaluation, 41/384 (10.7%) of
different-input pairs were flagged, including 16 same-detail pairs. Only
38/79 flags were exact. The combined method is better suited to ranking
a short list than deciding which reports to merge.

## Files and replication

- reports.jsonl lists the 192 generated reports and hidden input notes.
  pairs.jsonl lists 768 comparisons across development and evaluation.
  Join using topic, parent and requested language. The left model is
  Tiny Aya Global, the right model is Phi. summary.json includes thresholds,
  all slices, rates and counts. manifest.json hashes the other files.
- The generation archive records job IDs, generator hashes and prompt digests.
  The encoder receipt records the revision, input digest, model file hashes
  and 768 cosine scores in archive.pairs order. The offline replay recomputes
  the lexical scores, combined scores, thresholds and results using those
  saved cosines. It does not re-run neural inference. Use the optional
  encode module to regenerate cosines with the pinned encoder.
- The reproduction workflow documents the initial generation and encoder
  commands. Records are available in the [generation run](https://github.com/thomgiroux/mendacium-site/actions/runs/51098849092)
  and [encoder run](https://github.com/thomgiroux/mendacium-site/actions/runs/51099581351).
  The study is independent of the model developers.

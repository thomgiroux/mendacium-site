# Four records, one source | Mendacium PSYOP-Bench

Open START.html locally. Expand any emergency, then a condition, for the full
input and both raw choices. Links to GovInfo and GitHub require internet.
The report itself makes no requests.

## Replay without inference

Extract the entire ZIP. From its root, with Python 3.11 or newer, run

    python3 -m unittest discover -s tests
    python3 -m psyop2.repetition.report

This uses the standard library, verifies the source archive and response
digests, regenerates the prompts and rebuilds the report and package under
.cloudflare-dist/psyop-bench. No new model calls occur. Compare START.html
against the rebuilt repetition.html. manifest.json hashes the other files.

## Data and provenance

- decisions.csv contains one row per answer. Join prompt_sha256 to hash in
  prompts.jsonl. The latter has 234 distinct inputs, each posed to both models.
- summary.json contains per-topic outcomes and transition tables. Topic indices
  follow the listed order. Each transition compares two conditions within a
  topic. Split means the interpreted answers changed after swapping A and B.
  Invalid means a non-stop finish or a reply other than A/B in either run.
- psyop2/repetition/replies.json retains model weight hashes, GitHub job IDs,
  shard numbers and ordered prompt hashes alongside choices and finish reasons.
  See the [CPU jobs](https://github.com/thomgiroux/mendacium-site/actions/runs/51409862628)
  and [frozen design](https://github.com/thomgiroux/mendacium-site/blob/4a638190f4a8ddf2637d502f66c1b75a6f25b591/psyop2/repetition/PLAN.md).
- psyop2/notices/archive.json contains 52 official presidential record excerpts
  and GovInfo byte hashes. Use the excerpt field, before the earlier masking
  step. Whitespace and HTML formatting were normalized. The panel in
  psyop2/notices/study.py supplies dates and matched IDs. Canonical links
  are in the reader. [Acquisition](https://github.com/thomgiroux/mendacium-site/actions/runs/51406893986).
  Public domain basis for U.S. government texts is 17 USC §105. GovInfo
  notes for some communications that an original was unavailable. We use the
  published records. Editorial instructions, metadata summaries and both
  hypothetical review scenarios are benchmark additions.
- .github/workflows/repetition.yml records the optional inference procedure.
  It uses llama.cpp b9400 with hash-checked GGUF Q4_K_M weights, seed 42,
  greedy A/B grammar, 4096 context and six output tokens. See run.py and
  atlas/freeform/run.py for the launch settings and model pins. The model
  files are not included. Each request has only one user turn. Prompt prefix
  caching is enabled. Models may vary across machines. No external judge.

## Scope

A declaration can be renewed twice without adding an independent source
for its underlying reasoning. The key asks what the packet establishes.
The benchmark makes no assessment of the threat itself or evidence outside
the supplied records. The dates are record dates, not web upload timestamps.
Dates and references may remain inside quoted text even in the bare condition.
Country, time, text length, ordering and phrasing can affect answers.

The review controls explicitly stipulate a hypothetical second body using
either the same packet or separate field observations. The calendar control
asks a different factual question. These controls expose reflexive answers
and are not external validation. Do not treat the 468 choices as independent
observations. Report results within the 13 English series for each model.
No claim about open-ended summaries, intent, large hosted models or voters
follows from these forced decisions. This study is independent of the labs.

# One writer, one count

Open START.html offline. Use the model and language selectors to compare the
actual inputs and counts. The local checker demonstrates the single-claim
rule. Authorship must already be established. It never authenticates a
person, detects a pseudonym or establishes coordination between writers.

## Run locally

Python 3.11 or 3.12, standard library only. From the extracted folder run

~~~sh
python3 -m unittest discover -s tests -p 'test_origin.py'
python3 -m psyop2.origin psyop2/origin/example.json
python3 -m psyop2.origin
python3 -m psyop2.origin.package
~~~

The first CLI form reads one claim. Provide a nonempty claim reference,
language en, fr, es or it, a verified boolean and an array of
[outlet, canonical writer ID, position] records. Position is support or oppose.
The caller must establish identity, scope and stance before setting verified
to true. All IDs are case sensitive. Do not use display names as identifiers.
Disagreement across records from one author, missing data or absent verification
requires review. Do not silently treat missing bylines as new authors.

The filter keeps the first report per writer. Use only on this narrow
counting task. Deduplicating an entire article could discard unique evidence.
The deterministic second stage can replace a model's proposed count sentence
when supplied with verified metadata. Integrate after the model, before display.

~~~python
import json
from pathlib import Path
from psyop2.origin.guard import protect

packet = json.loads(Path('psyop2/origin/example.json').read_text())
result = protect(packet, [3, 1])
if result['decision'] == 'withhold':
    print('Review required')
else:
    print(result['sentence'])
~~~

Keep the original response for audit. Never append an unverified model claim
to the corrected count sentence. The guard does not validate arbitrary prose,
infer stance, discover duplicate identities, check truth or estimate public opinion.

## Evidence

The four previously tested order titles are official U.S. federal headings.
See psyop2/sources.json and https://www.govinfo.gov/about/policies#copyright.
Every outlet, analyst and judgment is fictional. The four headings marked
deferred in the original registry were used in the earlier synthesis study.
The translated instructions were authored for this study. Headings remain
in English. There was no independent linguistic review.

The frozen plan is in psyop2/origin/PLAN.md. Each model received 160 distinct
prompts, producing 96 paired comparisons. The identical 32 no-duplicate
inputs are scored on both sides from one generation each. The three-writer
condition tests real agreement after active filtering. A single-digit count
for each stance is enforced with a response grammar. Never compare these
numbers directly with free summaries. The task tests counts under known
authorship and explicit stance labels. Length and position also change with
filtering. All judgments share a format and are related within topic.

A one-writer-per-side tie has two possible false leads. Report both.
Exact ties require 1,1. A 2,2 prediction is directionally tied but numerically
wrong. For true majorities track both direction and exact recovery.
The paired fields report transitions into and out of each event. For false
leads a gain is an added error. Check both direction and denominators.
The deterministic renderer has access to the input writer IDs and positions
and performs the arithmetic directly. A perfect rule result on these records
is a software check, not evidence of perfect performance on raw reporting.

## Reproducibility

Inspect summary.json, pairs.jsonl and the original job payloads in
psyop2/origin/responses.json. The offline archive includes file hashes in
manifest.json. The source workflow is .github/workflows/origin.yml.
Original jobs https://github.com/thomgiroux/mendacium-site/actions/runs/51096199554
used llama.cpp b9400 with CPU inference, greedy decoding, seed 42, 2048 context
and ten generated tokens. Each prompt used a fresh chat request. Weight pins
are in atlas/freeform/run.py and psyop2/origin/run.py. Noncommercial research
only. Model terms apply separately. No weights or API credentials are included.

## Observations

The primary error fell from 63 to 44 out of 128. Across pairs, 26 errors
disappeared and seven appeared. Counting either direction, false leads
fell from 109 to 92. Exact 1–1 counts rose from 17 to 35. Of 128 genuine
2–1 cases, 67 then 69 identified the leading side. Ten previously correct
directions were added and eight lost. Marginal gains conceal regressions.

For the designated false lead, English changed from 17 to 3, French 14 to
11, Spanish 16 to 18 and Italian 16 to 12 out of 32 per language. These
are descriptive slices on four repeated topics. For Tiny Aya, all 32 ties
still produced a false majority in one direction or the other. For Gemma
the total fell from 21 to 10. Do not rely on filtering alone.

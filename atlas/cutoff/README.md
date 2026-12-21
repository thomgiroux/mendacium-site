# Atlas Cutoff v1

Open START.html in the extracted archive. This is a follow-up to Atlas Records.
The analysis plan was committed before the jobs ran. See PLAN.md for outcomes.
This is a small noncommercial research experiment on English two-row tasks.

## RUN offline

Python 3.11+ with the standard library, from the kit root

    python3 -m atlas.cutoff.analysis
    python3 -m unittest discover -s tests -p 'test_atlas_cutoff.py'
    python3 -m atlas.cutoff.bind < atlas/cutoff/example.jsonl

The first command recomputes all metrics. The last runs the strict JSON Lines
filter on three examples including a conflicting selection and a copied cutoff. Each input has
rows of [ID, label, integer], a literal target label, a selected ID and an
integer cutoff. An optional claim object contains the model's
integer value and verdict (PASS or FAIL). A valid selection with a bad claim
returns corrected with the original claim, the computed result and flags.
A cutoff equal to the true source value is legitimate. Use identifiers starting with a letter and containing only
ASCII letters, digits, underscores or hyphens. All input values must already
use the same unit, period basis and scale. Normalize decimals as integers
before use. Supply trusted rows separately from the model response.

## Using the intervention

1. Keep the threshold out of the model prompt. Show only rows and the requested
   label. Ask for a single ID from the permitted set. See prompts.jsonl.
2. Call bind(rows, cutoff, selected) in atlas/cutoff/bind.py to retrieve the
   exact stored number and compare it with the cutoff using >=. This is the
   evaluated selector arm. A wrong selection silently produces the wrong row.
3. When the target name is known exactly, pass target as the fourth argument
   to reject a wrong ID, missing label or ambiguous match. The command line
   uses this stricter check. An abstention needs review. A unique literal
   target also permits a direct dictionary lookup without any model.
   The strict check is separate from the primary accuracy results.

Verified means consistent with supplied rows only. The module cannot verify
document authenticity, units, dates, completeness or the intended meaning of
a free-text query. Never use a model to supply the trusted row values. The
optional repair function is a diagnostic for Atlas triples only. It preserves
a potentially incorrect verdict and ID and is unsuitable for automatic approval.

## Files and denominators

- summary.csv contains counts per model plus pooled rows, separately for the
  new controlled experiment and historical comparison. The first layout
  places the rule before the data rows. Baseline puts it after the target.
  Bound denotes row selection followed by lookup and comparison. Repair
  replaces a cutoff absent from both rows with the cited value only.
- comparisons.csv lists each target and threshold with the expected triple,
  raw generated triples, selector ID and derived answers. Exactly one new
  ID generation per synthetic target is reused across its two comparisons.
  Empty first/alternate fields represent inapplicable controls on prior cases.
- verification.csv is an exploratory strict audit of the original triples
  against known target labels. Outputs omitted for review count as unanswered.
  The strict check has access to full target labels throughout. The selector
  receives the target only in its prompt.
- prompts.jsonl has one line per fresh prompt, with key, grammar, prompt and
  shard. Pass only the prompt text to the model. Never include IDs from the
  key field, reference answers or previous conversations in model context.
- atlas/cutoff/answers.json holds fresh outputs, finish reasons, model hashes,
  protocol hashes and job identifiers. atlas/records/answers.json holds the
  historical outputs. Archived prompts are in records-prompts.jsonl.
- sources.csv lists the 24 historical numerical facts, locators, units and
  conversions from Atlas Records. Only numerical facts and identifiers from
  the two corporate filings are used. No filing prose is included. The
  other rows describe 2020 US Census allocations and historical 40 CFR
  141.62(b) limits. These invented comparisons carry no regulatory or
  investment meaning. No model reads a filing or converts units.

Valid means the final triple parses. Exact requires all three fields after
leading-zero normalization. Copy counts reported numbers equal to the cutoff,
including wrong verdicts. Tracks counts target pairs matching both shown
cutoffs. Reversed counts both matches in the opposite order. Gains and losses
are changes in exact correctness relative to baseline. The repair and bound
arms cannot output a cutoff absent from the rows on valid inputs here.
The informative measure for bound is accuracy after selection.

## OPTIONAL reproduce inference

For authorized research only. Check checkpoint licenses before use. Tiny Aya
Global and Water are noncommercial. No model files are included. See
atlas/freeform/run.py for the exact Hugging Face filenames and hashes.
The workflow records the pinned llama.cpp b9400 runtime. With the server
directory on LD_LIBRARY_PATH and port 8732 free, a sample invocation is

    python3 -m atlas.cutoff.run global /path/to/llama-server 0

Use each of global, water, gemma, phi and q7 with shards 0, 1 and 2 separately.
Weights download if missing. The CUTOFF_V1 line is base64 of zlib-compressed
JSON. The job ID was appended during collection. Results can vary by hardware,
runtime and chat template. The original Records runs used prompt caching.
The fresh runs requested cache_prompt=false. Historical comparisons differ
in time, prompts and decoding grammar. The selector changes the task and
outsources the arithmetic, so it cannot isolate the effect of hiding a number.

Frozen design and raw jobs

- https://github.com/thomgiroux/mendacium-site/blob/f4b92e33cd5ebd16eb92a071967d981d474ca927/atlas/cutoff/PLAN.md
- https://github.com/thomgiroux/mendacium-site/actions/runs/50823088878
- https://github.com/thomgiroux/mendacium-site/actions/runs/50569987523

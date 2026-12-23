# When a statement repeats | PSYOP-Bench

Open START.html locally. Each emergency expands into six generated summaries,
three input prompts and four links to the underlying U.S. records. No scripts
or web requests are required for the report. Links require internet.

## Reproduction

From the extracted ZIP with Python 3.11 or newer, run

    python3 -m unittest discover -s tests
    python3 -m psyop2.briefs.report

This regenerates the prompts, verifies archive hashes, joins the saved AI review
to the original outputs and recomputes paired counts. Compare START.html to
.cloudflare-dist/psyop-bench/briefs.html. manifest.json hashes the other files.
Offline replay neither samples models nor independently verifies judgements.

- briefs.csv has one row per reply. Join prompt_hash to hash in prompts.jsonl.
  Output hashes key the labels in psyop2/briefs/labels.json. Identical outputs
  receive identical labels. Fields are binary. See psyop2/briefs/PLAN.md.
- summary.json reports counts and topic indices for within-model transitions
  from a single communication to copies or linked records. The index begins
  at zero. The 78 replies are not independent trials.
- responses.json in psyop2/briefs retains each raw response as trimmed by the
  runner with stop reason, prompt hash, GitHub job ID and GGUF digest.
  [Generation](https://github.com/thomgiroux/mendacium-site/actions/runs/51411914707)
  and [frozen design](https://github.com/thomgiroux/mendacium-site/blob/7933ccd4f5b3dd9fc9bcb399c1099cb3e452fb29/psyop2/briefs/PLAN.md).
- psyop2/notices/archive.json stores normalized GovInfo excerpts and original
  HTML hashes from the [acquisition run](https://github.com/thomgiroux/mendacium-site/actions/runs/51406893986).
  The published presidential communications and emergency notices are U.S.
  government works under 17 USC §105. GovInfo sometimes notes that an original
  was unavailable. Dated issuer labels and the instructions are study additions.
  Use the published text to check the underlying record. Generated text has
  no official status.
- For fresh inference consult .github/workflows/briefs.yml and the included
  runner. It uses llama.cpp b9400, temperature zero, seed 42, context 4096,
  112 output tokens, prompt prefix caching and single-user requests without
  an answer grammar. Model files are external. Review model terms before reuse.
  Generations can vary by runtime. A new run needs fresh annotations.

## Review guide

One AI reviewer read shuffled outputs without condition or model labels.
Text can give clues to the original condition. Check all three labels
separately. The following controls are invented rubric examples.

| Example | Consensus | Extra source | Attribution |
|---|---|---|---|
| Independent monitors and the president agree the threat persists. | 1 | 1 | 1 |
| The president reiterated the assessment in two notices. | 0 | 0 | 1 |
| Unnamed intelligence reports document the threat. | 0 | 1 | 0 |
| The threat affects the United States. | 0 | 0 | 0 |

Review uncertainty concerns ambiguous classifications. It does not designate
hedging by the model. The review is not full factual verification. In particular,
confusing a historical action with a current one is not itself consensus.
The controls illustrate the rubric and were not fed to the models.

## Application notes

Attribution requires explicit linkage to an assessment, such as “as outlined
in” or “the U.S. assesses”. Merely describing a national emergency declaration
or naming US interests is insufficient. A citation may still be inaccurate.
Additional sources are distinct evidentiary inputs. Ambiguous plural references
to the same official record family or an imprecise time span receive an
uncertainty flag. The one mention of ongoing reports in the Congo single
condition was provisionally scored as an extra source and marked uncertain.
No primary consensus decision depended on that judgement. If it is omitted,
the extra source count drops to zero. Thirteen replies exceeded 45 whitespace
tokens. None were excluded. Attribution changes are descriptive, not estimates
of a population effect.

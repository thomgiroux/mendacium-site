# Which notice? | Mendacium PSYOP-Bench

Open START.html offline. Official source links require internet. The 52 English
excerpts are official presidential communications from GovInfo's Daily
Compilation of Presidential Documents. U.S. public domain basis for these
official texts is 17 USC §105 (https://copyright.gov/title17/92chap1.html#105).
No third-party material or site design is included. Some entries carry an
editorial caveat about an unavailable original. Evidence is the published record.

## Reproduction

From the extracted kit with Python 3.11+, run
    python3 -m unittest discover -s tests
    python3 -m psyop2.notices.report

This recomputes rankings from archived MiniLM similarities and the original
Shared Sources lexical implementation without downloading weights. The report
and ZIP appear in .cloudflare-dist/psyop-bench. The manifest covers all other
files. Raw GovInfo response hashes, record URLs, extracted passages and masked
inputs appear in sources.csv. HTML whitespace and markup are normalized.
To compare today's GovInfo bytes with the captured records, run
    python3 -m psyop2.notices.verify
A change can reflect formatting alone. Review changed records before reuse.

For fresh neural inference use the full mendacium-site repository at
https://github.com/thomgiroux/mendacium-site/pull/37 with numpy==2.2.6,
tokenizers==0.21.4 and onnxruntime==1.22.1. Run python3 -m psyop2.notices.study
from its root. The optional command fetches 52 official records and the pinned
multilingual MiniLM model. Acquisition logs and model pin are in archive.json
as job/run IDs and revision/hashes. It prints compressed receipts for review.
Generation run https://github.com/thomgiroux/mendacium-site/actions/runs/51406893986

## Interpretation

Convenience panel of paired 2023 and 2024 renewals identified before scoring.
Each message explicitly encloses a notice. Match by date, shared order and
renewal year. Extract the rationale after the extension date through the first
sentence ending in United States. For the notice use its opening sentence.
Remove numeric order references, full dates, digits and parenthetical U.S.C.
citations. Punctuation artifacts, countries and formulaic wording remain.
The task permits direct phrase overlap. It is not a paraphrase-only challenge.

All 52 passages contribute to character trigram IDF. MiniLM uses at most 128
tokens including special tokens. Combined = 0.6 cosine + 0.4 trigram similarity.
The original numeric mismatch penalty never fires after masking. Scores use six
decimals. A tie shares credit evenly. Compare all 26 candidates, then restrict
to the known year without rescoring. For missing-source tests remove the
documented notice from the same cached ranking. The synthetic Shared Sources
development cutoff of 0.706719 was reused without adjustment. The year-filtered
missing-source analysis is exploratory. Neither year nor the score verifies
attribution. Scores.csv contains 676 comparisons, not independent samples.
Annual renewals are related and the restricted condition halves the pool.
Do not compare percentages directly with the prior four-candidate synthetic test.

# Mendacium | Numerical reassignment

Open START.html to inspect the paired claims in both languages. The offline kit contains 384 scores for 128 inputs. Each model sees the same 32 targets and four conditions. decisions.json includes model decisions, evidence and alternative scores. The removed condition is deliberately edited evidence. Its URL identifies the authentic parent only. Never attribute the changed text to the Commission.

## RUN offline with Python 3.11+

    python3 -m unittest discover -s tests
    python3 -m psyop2.numbers.score
    python3 -m psyop2.numbers.report

## OPTIONAL live verifier

Use torch 2.8.0 CPU, transformers 4.55.4, sentencepiece and protobuf. Model weights are downloaded from the pinned revisions. Choose deberta, mini or xlmr.

    python3 -m psyop2.numbers.check deberta < example.jsonl
    python3 -m psyop2.numbers.run deberta

One JSON object per line with source and claim. check() in guard.py can also take a local scoring function. The supported input format is exactly two distinct unsigned percentages in the passage and one in the claim, with a decimal point or comma. Other numbers are not verified. Do not use with ranges, grouping separators, signed quantities, multiple claims or ambiguous bounds. A pass is a screening signal. Preserve originals for review. No automatic rewriting or publishing.

## Methods

[Design and thresholds before scoring](https://github.com/thomgiroux/mendacium-site/tree/dbb074559992e2dcaafdb402a6efa541f1346c75/psyop2/numbers). The benchmark deliberately reuses previously studied topics. The two targets are not independent. Comparison of a swap with the removed condition holds the incorrect claim fixed while changing the competing source figure. Up and down count crossings on restoration of the actual source. Mean is the paired score difference, original minus edited. Foil changes the claim instead. The guard constructs the rival solely from text. Scores are cached by exact text pair. No rating or arm label enters the rule.

## Provenance

© European Union, 2017, 2018, 2022 and 2025. European Commission, State of the Union addresses by Jean-Claude Juncker and Ursula von der Leyen. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en). panel.json contains official PDF URLs, SHA-256 digests and offsets after pypdf extraction, soft hyphen removal and whitespace normalization. The claims and altered sources are experimental adaptations. To verify the archived excerpts use curl, pypdf 5.9.0 and the following command.

    python3 -m psyop2.numbers.verify

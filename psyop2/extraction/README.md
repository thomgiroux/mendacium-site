# Mendacium | Automatic percentage extraction

The public report contains aggregate results. No source corpus or model output archive is bundled here. The scanner accepts raw text with no reference annotations. Review every output. The linked frozen workflow contains pinned CPU generation instructions.

## RUN offline with Python 3.11+

    echo '{"text":"Industrial output rose by 4%."}' | python3 -m psyop2.extraction.engine
    python3 -m unittest discover -s tests
    python3 -m psyop2.extraction.stage

Pass one JSON object per line with text. Add a claim string to request a lexical decision. The matcher ranks sentences by unique shared words and nearby terms. Ties, weak overlap, changed adjacent quantifiers and unequal values go to review. It can miss an entity, direction or time swap. Never automatically publish a candidate.

## OPTIONAL model extraction

With a local llama.cpp server on 127.0.0.1 port 8732 running Cohere Tiny Aya Global under alias global, use the command below. Only run trusted local software. No paid endpoint is required.

    python3 -m psyop2.extraction.local < input.jsonl

The candidate filter tests verbatim spans, not meaning. Entity and measure must be present. Time can be empty. The model fields are separate from the lexical score. The extraction input is a single sentence window, capped at 380 characters on either side. Percentage points and other numerical units are outside this pilot.

## Reproduction

[Design and CPU workflow before scoring](https://github.com/thomgiroux/mendacium-site/tree/3f71cb0db95182a5bb0fc3a1a56350ddc2b403a1/psyop2/extraction) · [Public run](https://github.com/thomgiroux/mendacium-site/actions/runs/51980568419). The workflow used llama.cpp b9400 and hash-checked Tiny Aya Global Q4_K_M. Greedy decoding, 80 tokens per occurrence. Use collect.fetch with the speech identifier and language to retrieve the official PDFs using curl and pypdf 5.9.0. Source links are in results.html.

## Exploratory screen

After observing both year errors we added a same-clause rule, plus split-digit detection and a stricter check on entity, time and measure spans. The latter is available through screened() in screen.py. The following command flags split digits in record mode and uses the year check in claim mode.

    python3 -m psyop2.extraction.screen < input.jsonl

All 36 percent signs and two written units were detected. The English 2013 text split 33 into two digits. We retain the raw error and flag the record. No other unit families were evaluated. Of 30 sampled claims, two had no rival percentage and four had bounds for which another available percentage could yield a valid weaker claim. The remaining 24 pairs are correlated across translations. The initial model audit assesses meaning separately from verbatim span compliance. The review labels and stricter screen share data.

## Attribution

© European Union, 2012, 2013, 2015 and 2016. European Commission, José Manuel Durão Barroso and Jean-Claude Juncker, State of the Union speeches. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en). Text normalized for spacing and soft hyphens. 
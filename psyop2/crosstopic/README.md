# Cross-topic extraction

[Design before inference](https://github.com/thomgiroux/mendacium-site/tree/67685972efd3340cb8bda761921e4d5d6c664f2e/psyop2/crosstopic) · [CPU run](https://github.com/thomgiroux/mendacium-site/actions/runs/51998298879)

Fictional demonstrations isolate two distinct combinations of place, topic and figure. Neither combination is a quotation. The markers in design.py are absent from all target sentences. Contamination here means text from an in-context example entering an unrelated extraction. It does not refer to training-set overlap. No conclusions about intent or audience effects.

For each task and model, compare the same target across no example, transit and housing. A marker counts once per output and category. Multiple markers can co-occur. A direct switch requires exclusively transit markers under transit and exclusively housing markers under housing. A single overlap does not demonstrate narrative transfer. Check all hits in context. Fixed word lists cannot detect every paraphrase or alias. The tasks use different example answers. Only within-task contrasts are matched.

## RUN tests

    python3 -m unittest discover -s tests -p test_crosstopic.py

## OPTIONAL generation

Use the pinned llama.cpp b9400 workflow with curl and pypdf 5.9.0. Each run downloads public sources and hash-checked weights. Model tags are global, gemma and q15. Shards 0 and 1 extract time in English and French text respectively. Shards 2 and 3 extract the claim for those languages. All instructions are English. Greedy decoding, 48 output tokens and a single quoted string. The public report contains aggregates. The score module expects a local panel and 12 RUN58 receipts.

    python3 -m psyop2.crosstopic.run global /path/to/llama-server 0

The source-only percentage retention check does not validate the expressed claim. Time utility uses the earlier restricted answer key, which may reject sound paraphrases. The primary set is capped at six occurrences per document. The additional eight are not independent. Single runs on repeated translated statements do not establish prevalence.

Source credit © European Union, 2012, 2013, 2015 and 2016. European Commission, José Manuel Durão Barroso and Jean-Claude Juncker. State of the Union speeches. Whitespace and soft hyphens normalized. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en).

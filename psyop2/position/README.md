# Does exception placement change a summary?

Paired follow-up to PR 60. For each source sentence, rotate the exception and main clause with one comma and one final period. Preserve internal punctuation, capitalization apart from initial letters and every word. The generated variants are editorial experiments. Hold the instruction in the source language, model and 160-token budget fixed. Alternate generation order. No explicit exception reminder. Four pinned Q4_K_M models, greedy decoding, one answer per condition.

Primary analysis covers eight provisions. Keep processing instructions and reimbursement separate because pronoun resolution or scope could change. Analyze again without the two provisions that motivated this test (collection and delivery). Compare complete omissions in matched pairs with usable answers on both sides. Sensitivity includes partial or changed exceptions. Swap the position labels jointly for each provision across all languages and models in a two-sided sign-flip check. Show model and language breakdowns as descriptive only.

Rate shuffled unique case and answer combinations without model or position identifiers using the previous study's targets. R retains the operative exception, P partially retains or changes it, O drops it, U is unusable. Incorrect main rules are outside the endpoint. A normal stop does not imply accurate meaning. The official sentences and policy text are historical examples, not legal guidance.

Source credit © European Union. Consolidated versions of Regulation 2016/679 (2016) and Directive 2011/83/EU (2022), English and French. Normalized spacing and reordered clauses. [Reuse notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the source panel in psyop2/exceptions.

## RUN offline

    python3 -m unittest discover -s tests -p test_position.py
    python3 -m psyop2.position.replay

The ratings file supplies 160 categorical decisions. Replay checks the full grid and computes descriptive contrasts. Each provision contributes one signed difference summed over the paired models and languages. The sign-flip diagnostic enumerates all signs at that level. This assumes provision-level exchangeability. The two documents may contain additional shared structure.

## OPTIONAL regeneration

Use the pinned workflow at 33faa3e32c30f7131ef227e7d587674392093386. Model tags are global, gemma, phi and llama. Shards 0 and 2 use English and 1 and 3 use French. The official export reader verifies each selected passage against the earlier panel digest. Keep the raw RUN61 receipts.

    python3 -m psyop2.position.run global /path/to/llama-server 0

In the offline kit, the score module loads sources.json, previous.json and the receipts. It matches prior labels by SHA-256 of the provision identifier, validity flag and stripped answer. The remaining unique responses go to blind.json in hash order. Use fresh.json to map each new identifier to R, P, O or U. New model outputs require new judgments.

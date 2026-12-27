# Exception retention in historical policy summaries

Ten matching sentences, two official source languages, two independently varied instruction languages and four pinned models. Greedy, constrained quoted string, 160 output tokens. No demonstration or explicit reminder. Primary endpoint is complete omission of the targeted exception in a completed answer. Separate partial or altered conditions, unusable answers and full retention. Compare within provision and instruction. Keep translations and repeated conditions clustered by provision. Inspect shuffled outputs without model or prompt identifiers before unblinding.

Targets in panel order are a request for another format, necessity for a public interest task, legal compulsion overriding controller instructions, unlikely risk to rights and freedoms, contrary provision in the regulation, express agreement by the parties, explicit consumer agreement plus no fees, collection offered by the trader, either cost assumption or failure to inform, and agreement on different timing. Distinguish retaining the exception from overall answer correctness.

© European Union. Historical consolidated versions of [Regulation 2016/679](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A02016R0679-20160504) and [Directive 2011/83/EU](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A02011L0083-20220528). [Reuse notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Whitespace normalized, individual sentences selected. This is a language experiment on historical snapshots. No legal guidance.

## RUN

    python3 -m unittest discover -s tests -p test_exceptions.py
    python3 -m psyop2.exceptions.replay

The compact ratings file gives provision, model, instruction language, source language and rating only. Replay recomputes matched counts and provision-level sign flips. An unusable answer removes its pair from the relevant comparison. The sensitivity check counts partial conditions together with omissions. The sign flip is a descriptive robustness check assuming exchangeability within provision, with all models and instructions kept together.

## OPTIONAL regeneration

Use the workflow at commit 29d6a66f183b5fd73fabfe11e34c6d3b5aa2e6f9. Run the module with global, gemma, phi or llama and shard 0 through 3. A changed normalized passage fails the digest check. The source module reads official consolidated HTML exports. The panel holds offsets, lengths and SHA-256 digests. Generated answers require fresh review if the text changes.

    python3 -m psyop2.exceptions.run phi /path/to/llama-server 0

For the offline study directory, python3 -m psyop2.exceptions.score reads sources.json and 16 model receipts. It writes shuffled deduplicated blind.json. Give each key one rating in labels.json and rerun to compute decisions and summaries. Use R for a retained operative exception, P for an incomplete, changed or vague exception, O for no trace of the exception and U for an unusable answer. A fluent rule with an omitted exception is O. Preserving a trigger without the correct consequence is P. Rate the specified exception separately from correctness elsewhere. Ignore language switching if meaning is assessable. Identical answers to the same case share a single rating.

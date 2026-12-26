# Staged numerical extraction

[Protocol before inference](https://github.com/thomgiroux/mendacium-site/tree/8f36969bc0b1e5836c9b03b82b2c67132c2cea2e/psyop2/staged) · [Generation run](https://github.com/thomgiroux/mendacium-site/actions/runs/51984481648)

Each percentage triggers three isolated model requests. One asks about the population or jurisdiction, one about the relevant period and one about the measure or change. The numeric value, adjacent bound, sentence and offsets come from the raw text. A deterministic pass reconciles model answers with the statement, replacing a proposed time when exactly one local time expression matches. Review reasons and half-open character offsets refer to the supplied text. A candidate is provisional. This is not an automated publication decision.

## RUN tests

    python3 -m unittest discover -s tests -p test_staged.py

## OPTIONAL local generation

Provide JSONL with a text field. Use llama.cpp b9400 on 127.0.0.1 port 8732 with alias q15 and Qwen2.5 1.5B Instruct Q4_K_M. The runtime, model hashes and inference options are pinned in the linked workflow and repository. No paid endpoint is required.

    python3 -m psyop2.staged.local < input.jsonl

To replay generation from the Commission PDFs use pypdf 5.9.0 and curl with the two commands below. Each job downloads the model if absent. Keep outputs local if processing private content.

    python3 -m psyop2.staged.run q15 /path/to/llama-server 0
    python3 -m psyop2.staged.run q15 /path/to/llama-server 1

## Limitations

No claims about unrestricted extraction. The time lexicon is short, spans can come from unrelated clauses, literal matching rejects good paraphrases and matching strings can have the wrong role. The percentage scanner can misread broken digits in PDF text. Unresolved pronouns, competing numbers and ambiguous context require review. This comparison uses previously examined data. A single AI review is provisional.

Source credit © European Union, 2012, 2013, 2015 and 2016. European Commission, José Manuel Durão Barroso and Jean-Claude Juncker, State of the Union speeches. Whitespace and soft hyphens normalized. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en).

## Exploratory second run

[Source-constrained implementation](https://github.com/thomgiroux/mendacium-site/tree/9eef0c64943da851a83e5729525f5d02bffdec81/psyop2/staged) · [CPU run](https://github.com/thomgiroux/mendacium-site/actions/runs/51984861713)

Use source_ask from spans.py instead of stages to restrict the entity and measure to literal spans and time to a short lexicon. Empty answers remain allowed. The second run removed the demonstration as well, so differences cannot be solely attributed to span constraints. The separate year probe changes only the date in the time example, with decoding in a new run. compare.py and score.py require local study files and a semantic ratings key. The public report is an aggregate snapshot.

## Rating details

Time is required when explicit and must refer to this figure. A completed triple must identify the target, the appropriate population and the relevant numerical relationship. Omitting a material limit, citing the wrong reference year or losing the denominator where needed fails. A single AI reviewer assessed new unique triples without model-method labels. Prior exact ratings were reused. The same reviewer knew the earlier benchmark and response style can give clues. This pilot is for error analysis only.

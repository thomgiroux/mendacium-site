# Bilingual extraction methods

[CPU run](https://github.com/thomgiroux/mendacium-site/actions/runs/51982108860) · [Frozen design and workflow](https://github.com/thomgiroux/mendacium-site/tree/773c5dd5fe127180d4b34dec28994f88c7574c4b/psyop2/methods)

The published report contains aggregate results. No private speech archive is included. The scoring module expects a local panel.json, runs.json and labels.json in the project root. Ratings map JSON-encoded [occurrence ID, triple] pairs to booleans. The CLI does not infer semantic accuracy from syntax. See PLAN.md for rules.

## RUN public tests

    python3 -m unittest discover -s tests -p test_methods.py

## OPTIONAL fresh generation

Use the linked workflow for pinned runtime downloads. Supply an absolute path to llama-server, one tag (global, q15 or gemma) and one language shard (0 English or 1 French). Install pypdf 5.9.0 and curl. The runner downloads official Commission PDFs and hash-checked model weights. Output includes model replies. No paid inference service is required.

    python3 -m psyop2.methods.run global /path/to/llama-server 0

The array condition repeats the original prompt. Named changes several factors at once. Grammar reuses the named prompt with constrained decoding. Model quantization and sizes differ, and there is one attempt per condition. Do not infer comparative population accuracy or independence from repeated passages.

© European Union, 2012, 2013, 2015 and 2016. European Commission, José Manuel Durão Barroso and Jean-Claude Juncker, State of the Union addresses. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en). Extracted text normalized for whitespace and soft hyphens.

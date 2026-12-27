# Political claim extraction under output limits

Hold each prompt, source, model and decoding rule fixed. Rotate 24, 48 and 128 token caps. Compare finish codes, then inspect whether a marked percentage loses its scope, bound or context. Separate incomplete strings from omissions in finished strings. Check prefix agreement against the longest run. Inspect source evidence before scoring. Report repeated observations descriptively.

Use all 38 speech occurrences from the preceding study. Report eight invented exception probes separately. These are stress tests, never historical statements. The transit demonstration was selected after observing truncations in the previous experiment. This is a follow-up on the same material.

## RUN

    python3 -m unittest discover -s tests -p test_lengthguard.py

Use protect(record, reply, document=normalized_document) from psyop2.lengthguard.guard. The record must be a trusted complete sentence from the extraction engine. The reply is a pair of a JSON string and the actual finish reason. A caller may supply a retry callback returning a new pair, or omit it to use source evidence immediately. Set max_chars for hard display limits. Render only the returned text with its status and attribution. Review has no text. Never treat a returned source sentence as a verified standalone summary. Supply the full normalized document to check its hash and offsets against the record. The caller remains responsible for authenticating the original evidence and boundaries.

## Reproduction

The first PR commit contains the inference workflow. Use the pinned runtime and weights, pypdf 5.9.0 and the following command with global, gemma or q15 and shards 0 through 3.

    python3 -m psyop2.lengthguard.run global /path/to/llama-server 0

The final workflow tests the guard and static report offline after setup. The generated study uses normalized European Commission State of the Union excerpts, © European Union 2012, 2013, 2015 and 2016, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The report links all PDFs.
The score module reads sources.json and twelve model receipts from a local study directory. Run python3 -m psyop2.lengthguard.score there with the project on PYTHONPATH. The keys module is a study-specific lexical diagnostic. Guard uses neither the answer key nor a model judge.

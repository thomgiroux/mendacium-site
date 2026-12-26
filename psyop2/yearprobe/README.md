# Demonstration years in political time extraction

[Inference commit](https://github.com/thomgiroux/mendacium-site/tree/c7454a85afc408631a04e2bfc9239938f14cbbcf/psyop2/yearprobe) · [CPU run](https://github.com/thomgiroux/mendacium-site/actions/runs/51989488898)

The same English time-field question is used in four conditions. Only the year changes between the dated examples. The comparison to an absent example changes both content and length. No source sentence contains either demonstration year. The stronger tracking check requires two exact responses on the same target. An echo in one condition can also reflect a model preference. Absent-year counts include four-digit strings in 1000–2999 absent from the target, not all forms of temporal error.

The original 30 cases and the eight extra cases have been studied previously. Outputs repeat speakers, topics, translated sentences and sometimes the same sentence with a different marked quantity. Do not use independent-trial significance tests or extrapolate to a population of systems. Instructions are English throughout. One AI-authored time key accepts limited normalized answers and counts an empty string only for targets without explicit time. This secondary key was written before reviewing the new model outputs, separately from the frozen design. The key uses the deadline rather than announcement for a target, and the performance period rather than the comparison period for initiatives.

## RUN tests

    python3 -m unittest discover -s tests -p test_yearprobe.py

## OPTIONAL replication

Use the pinned workflow for llama.cpp b9400 and hash-checked GGUF models. Use curl and pypdf 5.9.0. Supply the absolute server path and one shard (0 English, 1 French) for each of global, gemma and q15. Each job downloads public PDF sources and weights. It prints a JSON receipt tagged RUN57 containing model ID, weight digest, source hashes and every response. The scoring module expects panel.json and six local model receipts in the study root. The public report is an aggregate snapshot.

    python3 -m psyop2.yearprobe.run q15 /path/to/llama-server 0

© European Union, 2012, 2013, 2015 and 2016. European Commission, José Manuel Durão Barroso and Jean-Claude Juncker, State of the Union addresses. Whitespace and soft hyphens normalized. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en).

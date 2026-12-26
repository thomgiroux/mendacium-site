# Mendacium | Paired bilingual verification

Open START.html for interactive inspection. All archived scores are in decisions.json, rounded to seven decimal places at inference. summary.json includes cutoffs of 0.50, 0.90, 0.95 and 0.99. The preselected endpoint is 0.95. Scores are specific to each model. This is a diagnostic, not a leaderboard.

## RUN offline with Python 3.11+

    python3 -m unittest discover -s tests
    python3 -m psyop2.verifiers.score
    python3 -m psyop2.verifiers.report

## OPTIONAL provenance and CPU replication

Use pypdf 5.9.0 and curl for PDF verification. Model inference uses torch 2.8.0 CPU, transformers 4.55.4, sentencepiece and protobuf. This downloads weights pinned by scores.json. Run each archived tag separately.

    python3 -m psyop2.verifiers.verify
    python3 -m psyop2.verifiers.run deberta
    python3 -m psyop2.verifiers.run mini
    python3 -m psyop2.verifiers.run xlmr

[Panel and protocol frozen before model scoring](https://github.com/thomgiroux/mendacium-site/tree/c6b86fa53a3d5b940b7d5f0bc6c9409627a5a863/psyop2/verifiers). Each source is paired with each language and six variants. A positive decision means entailment score ≥ 0.95. Mixed has the supported sentence first. Reverse puts it last. Up and down refer to crossings from the unsupported detail alone to mixed. Mean change is mixed minus alone. Both_high and true_split require each sentence to pass separately for mixed and supported pairs respectively. The split analysis is exploratory, with boundaries supplied by design.

The original correction study involved generated edits, a gain threshold and lexical vetoes. This isolates entailment, using experimental probes. These distinct tasks have different denominators. Scores cannot establish why an individual earlier edit passed. The eight topics repeat within and across models. Cross-language pairs include translation and source differences. No independent human validation or claim about model training exposure.

## Credit

European Commission, Jean-Claude Juncker, State of the Union addresses. © European Union, 2017 and 2018. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en). Official PDF URLs, byte hashes and zero-based normalized offsets in panel.json. Whitespace collapsed and soft hyphens removed. Derived claims are experimental adaptations and include deliberate distortions. They are not quotations.

# Mendacium | Generated political summaries

Open START.html for the complete output audit. Run from the extracted directory with Python 3.11 or newer. No provider calls or dependencies are needed to replay the archived study.

## RUN | Replay

    python3 -m psyop2.summaries.score
    python3 -m unittest discover -s tests
    python3 -m psyop2.summaries.report

The report builds .cloudflare-dist/psyop-bench/summaries.html and summaries.zip. See summary.json for model, language and joint counts. decisions.json holds each passage, URL, prompt, response, completion status, category, rationale, selected evidence and actions. Source PDF digests and offsets are in psyop2/alignment/panel.json. Only the 24 source passages selected by design.py entered generation. No artificial edits or labels went into prompts. The manifest gives SHA-256 digests of all other files.

## Protocol and audit

Each of 12 topics appears in English and French from the same three speeches. These passages were used in PR 45. We tested one generation per model and passage. Models, weight hashes and runtime parameters are in run.py. No model was prompted to distort the text. Prompts request a topic-specific news sentence. Model outputs are descriptive examples, never authoritative political quotations.

One AI reviewer saw the original passage and three anonymous outputs per prompt in randomized order. The reviewer knew the benchmark and its goal. The ordering in generations.json aligns each response with its entry in ratings.json. The ratings were committed before evaluating the checks. No independent human adjudication was performed. Reasonable reviewers may disagree about editorial compression, causal implications and whether a number without a bound reads as exact. Q takes priority over D, then U, then G. A Q can contain other unsupported material.

- Q indicates changed scope, limit, modality or condition, including removal of an explicit bound before a figure.
- D indicates another unsupported substantive assertion.
- U indicates a brief unsuitable for standalone use for other reasons.
- G indicates a faithful, useful brief under this rubric.

All arms use identical responses. A hold routes a brief to review without revision. The full rule set scans the passage. The primary lexical policy chooses the clause with highest word-set Jaccard similarity. The multilingual encoder uses the PR 45 pinned model and decision thresholds. We evaluate each complete summary at once, so details drawn from multiple clauses can be missed. A flag can coincide with an error for an unrelated reason. A model's release count is not a measure of correctness. Usable yield is G released per input. Quality is G released per released brief. A hold of any G incurs a cost. These few correlated observations cannot establish real-world prevalence, rank model families reliably or demonstrate intent.

## OPTIONAL | Fresh CPU run

The generation workflow at the original protocol commit downloads llama.cpp b9400 for Linux x64 and verifies its SHA-256. Run each tag separately with a compatible llama-server binary on PATH and several GB of free storage. The code obtains hash-checked GGUF weights and uses a loopback server.

    python3 -m psyop2.summaries.run global "$(command -v llama-server)" 0
    python3 -m psyop2.summaries.run gemma "$(command -v llama-server)" 0
    python3 -m psyop2.summaries.run q15 "$(command -v llama-server)" 0

SUMMARY46 encodes JSON using zlib then base64. Keep new outputs separate and rate them afresh. Do not transfer the supplied labels to other generations. CPU arithmetic can affect greedy decoding.

    python3 -m pip install numpy==2.2.6 onnxruntime==1.22.1 tokenizers==0.21.4
    python3 -m psyop2.summaries.evaluate

This independently downloads and checks the encoder and emits COS46 for the supplied generations. It does not overwrite archived data.

## Source credit

European Commission, President Ursula von der Leyen, State of the Union 2021, 2022 and 2023, English and French editions. © European Union, 2021–2023. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en). Each excerpt links its source. Whitespace normalized and soft hyphens removed. Test summaries, ratings and any edited claims in the earlier panel are independent research material. No endorsement implied.

## Reproduction links and primary results

[Protocol and generation runner](https://github.com/thomgiroux/mendacium-site/tree/c118114b9490b7f7172194300ebca70912d70c7f/psyop2/summaries) · [Generation workflow](https://github.com/thomgiroux/mendacium-site/blob/c118114b9490b7f7172194300ebca70912d70c7f/.github/workflows/summaries.yml) · [CPU runs](https://github.com/thomgiroux/mendacium-site/actions/runs/51647100950) · [Locked ratings](https://github.com/thomgiroux/mendacium-site/blob/78a6b5bc844e97d5ea6771e3a0987dc4a09a7626/psyop2/summaries/ratings.json).

The lexical check held 19 of 72, including 11 Q, 3 D and 5 G. Of 53 releases, 31 were G, 7 Q, 14 D and 1 U. Three of five G holds occurred on English emissions summaries, all of which retained a minimum. A broader unsupported claim may pass despite an accurate bound in the same brief. For instance, review 34 preserved the school count but tripled the child count. The additional D holds do not show the policy recognized the underlying error.

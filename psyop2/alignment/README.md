# Mendacium | Qualification Guard · Bilingual alignment

Open START.html. The English and French pilot compares full-passage checks with a clause selected by a multilingual encoder and a word-overlap baseline. The earlier US examples are reported separately. Use this for review triage only. Neither intent nor factual accuracy is assessed.

## RUN | Offline, Python 3.11+

    python3 -m psyop2.alignment.lexical < example.jsonl
    python3 -m psyop2.alignment.score
    python3 -m unittest discover -s tests
    python3 -m psyop2.alignment.report

Supply one JSON object per line with source, claim and lang (en or fr). The lexical tool uses the first clause maximizing word-set Jaccard similarity and requests review for zero overlap even without a flag. The evaluation reports rule flags alone for this comparator. The score command replays the archived encoder similarities and both baselines. The report rebuilds under .cloudflare-dist/psyop-bench. See decisions.json for every input, matched clause, similarity and flag. SHA-256 digests are in manifest.json.

## Findings

| Sample | Full passage pairs passed | MiniLM | Word overlap |
|---|---:|---:|---:|
| English excerpts |14/18|17/18|17/18|
| French excerpts |10/18|17/18|17/18|
| English paraphrases |5/6|6/6|6/6|
| French paraphrases |5/6|5/6|5/6|
| Earlier English development |12/16|13/16|13/16|

Pass means the faithful claim clears and its edited counterpart triggers review. Each primary passage also has a faithful neighboring control excluded from pair counts. Counting both types of faithful excerpt, false alarms fell from 10/36 to 0/36 in English and 14/36 to 0/36 in French. One edit per language was missed before and after. No evidence here favors the costlier encoder over word overlap. Inspect EN 16 (can), FR 10 (dépassait) and FR-extra 3 (ou plus). An unchanged miss count does not imply identical errors in other data.

The main panel uses 18 matched topics, each with the preceding sentence, target and following sentence. Eleven numerical bounds or approximations, two modal changes and five conditional changes per language. Explicit exceptions and complex eligibility are under-tested. Several prompts contain pronouns or fragments and depend on local context. The French baseline is new. Do not interpret between-language differences as differences in language capability. Excerpts favor matching, the author selected both claims and rules, labels lack independent adjudication and the 12 exploratory rewrites reuse six topics. No inference about generalization beyond these three speeches. The word-overlap comparator was added after protocol freeze. This is standalone review, not a test of a downstream generator.

## OPTIONAL | Encoder and fresh verification

    python3 -m pip install numpy==2.2.6 onnxruntime==1.22.1 tokenizers==0.21.4 pypdf==5.9.0
    python3 -m psyop2.alignment.guard weights download
    python3 -m psyop2.alignment.guard weights check < example.jsonl
    python3 -m psyop2.alignment.run

Download needs curl and network. Check uses verified local weights. Keep each clause and claim within 128 tokenizer tokens. Fresh verification retrieves official PDFs and pinned model files again, checks the source bytes and spans and emits a compressed JSON receipt (base64 then zlib to decode). The archive is preserved. Scores use mean pooling, cosine rounded to six decimals, a 0.08 margin and review below 0.35. These thresholds are heuristic.

[Protocol](https://github.com/thomgiroux/mendacium-site/blob/1d8ec861d59e8a46fe96c6a2f3e7ec4e2eef7fa3/psyop2/alignment/PLAN.md) · [Primary CPU run](https://github.com/thomgiroux/mendacium-site/actions/runs/51645419967) · [Extended run](https://github.com/thomgiroux/mendacium-site/actions/runs/51645580528). The extended run reproduced all original cosine vectors exactly.

## Attribution

European Commission, President Ursula von der Leyen, State of the Union 2021, 2022 and 2023, official English and French Press Corner PDFs. © European Union, 2021–2023. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en). No endorsement implied. Each row links its source and provides SHA-256 and a zero-based character start in pypdf text joined by spaces, with soft hyphens removed and whitespace collapsed. Source length determines the end. Edited and paraphrased claims are AI-authored experimental changes. Earlier US development rows use GovInfo presidential addresses, federal works under 17 USC §105. Their offsets refer to normalized HTML text in PR 44.

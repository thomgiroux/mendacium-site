# Mendacium | Bilingual correction transfer

Open START.html for the evidence reader. The safeguard and archived analysis use only Python 3.11+ standard libraries. No API key, model weights or network are required to run the check.

## RUN | Check drafts and replay

    python3 -m psyop2.transfer.guard < example.jsonl
    python3 -m psyop2.transfer.score
    python3 -m unittest discover -s tests
    python3 -m psyop2.transfer.report

Supply one JSON object per line with source, draft and candidate text. Optional finish defaults to stop. Any other completion status requests review. The output contains the selected text, decision, token changes and reasons. When the system requests review the original is retained for comparison. Do not automatically publish a retained draft or interpret acceptance as proof of factual accuracy.

The comparison normalizes Unicode and case and tracks words, numeric tokens and selected symbols. It checks novel token spans against the source and requires a matching neighbor unless the complete token sequence matches the source. It flags deleted source phrases, unsupported joins and unmatched digit values. Edits spanning more than three blocks or removing over 45% of tokens require review. The method cannot resolve reordered actors, units, negation, syntax, source reliability or all punctuation. Paraphrases and differences between local digit conventions can produce false alarms. No language-specific thresholds are fitted.

## Experiment

[Protocol frozen before generation](https://github.com/thomgiroux/mendacium-site/blob/9a851b62877323e2ba049a09dacb695b2d02eaed/psyop2/transfer/PLAN.md) · [CPU jobs](https://github.com/thomgiroux/mendacium-site/actions/runs/51881232111) · [Earlier protocol](https://github.com/thomgiroux/mendacium-site/blob/b1b29c5ee7b8199d0e92046b835eb76aac2f3231/psyop2/correction/PLAN.md).

Returning editors are Tiny Aya Global, Gemma 3 4B and Qwen2.5 1.5B. New editors are Phi-4 Mini and Llama 3.2 3B. One request per model, draft, language and topic. Eight matched topics, two languages and faithful/flawed drafts. All 160 attempts retained. Same factual correction instructions as PR 48. Style editing was excluded. Each error type has one topic, which limits interpretation. New dates and subject matter may explain differences from the earlier panel. No population estimates or model ranking.

The same AI that authored the drafts reviewed distinct source/output pairs once, with draft, editor and condition hidden during coding. No independent human assessment. The source passage is the only reference. A different unsourced fact is a new error even where the original mistake disappears. An unchanged mistake is inherited. Mere omission of a target is not a repair. G is a usable brief with the correct target, U correct target but unusable form, S seeded error, B seed plus additional distortion, N different wrong target, R correct target plus new error, O omitted target, X omitted target with a new error and A ambiguous target. On faithful drafts, a newly inserted seed also counts as a new error.

A blocked edit can contain an unrelated mistake. Counts of prevented distortions describe the difference between proposal and retained text, not proof that the rule identified the exact issue. A blocked clean repair incurs a cost. Usable yield counts clean repairs plus preserved faithful briefs across all attempts.

decisions.json retains source links, normalized offsets, task text, raw outputs, ratings and review reasons. decisions.csv is a spreadsheet export with protective apostrophes on potential formulas. diagnostics.json contains the exploratory comparisons. summary.json reports each language, paired discordance, editor and topic. manifest.json lists SHA-256 digests for the other package files. The report rebuilds under .cloudflare-dist/psyop-bench.

## OPTIONAL | Fresh CPU runs

Use the [generation workflow](https://github.com/thomgiroux/mendacium-site/blob/9a851b62877323e2ba049a09dacb695b2d02eaed/.github/workflows/transfer.yml) for pinned runtime details. Requires curl, llama.cpp b9400 and several GB of disk for each editor. Weights are hash checked against run.py and psyop2/summaries/run.py. One greedy response with a 96-token cap and seed 42 using Q4_K_M. Fresh outputs require fresh assessment. MOVE49 payloads are zlib-compressed JSON in base64. No provider calls.

    python3 -m pip install pypdf==5.9.0
    python3 -m psyop2.transfer.verify
    for model in global gemma q15 phi llama; do
      for shard in 0 1; do
        python3 -m psyop2.transfer.run "$model" "$(command -v llama-server)" "$shard"
      done
    done

## Source credit

European Commission, President Ursula von der Leyen, 2020 and 2025 State of the Union addresses. © European Union, 2020 and 2025. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en). The panel contains links to the official English and French PDFs, raw SHA-256 values and zero-based offsets in text extracted by pypdf with whitespace collapsed and soft hyphens removed. The source length gives each span. Drafts and model edits were created for testing. No endorsement implied.

## Findings

| Flawed drafts | English new errors | French new errors |
|---|---:|---:|
| PR 48, three returning editors | 2/24 | 10/24 |
| New passages, three returning editors | 4/24 | 7/24 |
| New passages, two additional editors | 0/16 | 5/16 |
| New passages, all editors | 4/40 | 12/40 |

For all five editors there were ten French-only new distortions, two English-only, two in both and 26 in neither language on the matched flawed drafts. Excluding the firefighting topic in an exploratory check leaves 8/35 French and 4/35 English. The direction is not universal. Qwen2.5 had one English and zero French errors on flawed drafts. Tiny Aya Global had one English and four French errors, with five of its six clean repairs retained.

Across 160 proposals the gate blocked 16 new errors on flawed inputs and 14 on faithful inputs. It requested review 100 times, accepted 27 changed outputs and left 33 untouched. It retained 19 of 34 clean repairs. In the 80 flawed cases the final text still contained 61 inherited errors. One accepted change still attributed the IMF estimate to the ECB. A rule that only checks changed tokens cannot validate inherited facts.

Usable briefs rose from 88 after unrestricted editing to 99 after the check, compared with 80 unedited. This relies on the balanced mix of starting conditions. On faithful inputs the safeguard recovered 26 usable results. On flawed inputs it lost 15. No general zero-error guarantee follows. Two length-capped proposals were retained for analysis. The 160 responses corresponded to 121 distinct source/output combinations.

An exploratory replay on the earlier PR 48 factual corrections sent 74/96 to review, blocked all 23 new errors and blocked 16 of 20 clean repairs. This older panel influenced development. The replay is diagnostic only.

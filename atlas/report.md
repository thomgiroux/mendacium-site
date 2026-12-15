# Atlas v0.1 · Recovering evidence without hiding regressions

December 2026 · Synthetic research snapshot for review

## Result

On the public Proof v0.2 regression, a combined extractor recovered 233 of 288 complete vectors versus 86 for the unchanged baseline. Independent veto-policy trials exposed two false approvals in one family. All three proposals failed at least one prespecified check. No change to Proof or real decision control is recommended.

## What Atlas automates

The system prioritizes hypotheses from development errors, composes existing operators, runs local models, keeps losing trials and checks advancement separately for each policy family. It is a bounded greedy search over three human-readable operators. The two follow-up designs were engineering investigations prompted by the public regression. The Python loop does not invent arbitrary code or run open-ended agents.

[The AI Scientist](https://arxiv.org/abs/2408.06292) connects idea generation, experiments and writing. [Agent Laboratory](https://arxiv.org/abs/2501.04227) organizes research tasks across LLM roles. [Co-Scientist](https://arxiv.org/abs/2502.18864) generates, critiques and ranks hypotheses. The [Darwin Gödel Machine](https://arxiv.org/abs/2505.22954) maintains an archive of modified coding agents evaluated on benchmarks. Atlas deliberately restricts the search space. Its useful distinction is a replayable chain from individual evidence mappings through a simulated policy to a family-specific rejection, including decisive errors hidden by aggregate gains. These are engineering choices. No novelty, superiority to those systems or real-world validity is established.

## Design

1. Provenance hashes the frozen Proof engine, transfer generator, encoder code, dictionary, model files and trial sources. The evidence ledger includes raw and transformed text, field links, archive choice, predictions and elapsed time. Proof offsets refer to transformed lines. Original lines are separately checked against generated sources. The synthetic inputs confer no rights to external data.
2. The generator samples integer fields and limits before rendering. One extra field is irrelevant. An authoritative revision can supersede disputed records. A missing, unresolved or qualified reading supplies no exact value. Gold evaluates all possible Boolean completions of uncertainty. This intentionally ignores inferences from bounds. No labels or policy family names enter field matching.
3. The baseline uses Proof v0.2 WordNet + MiniLM L6 with one optional archive read. Neural inference uses ONNX locally. Search prioritizes by four times the wrong-field count, the missed-field count and three times the false-approval count for context, focus and entailment respectively. The finite budget tests each remaining feature once against the current incumbent. Context filters tentative or withdrawn primary assertions and handles explicit numeric corrections. Focus removes common reporting words from embedding inputs. Quantized [DeBERTa NLI](https://huggingface.co/Xenova/nli-deberta-v3-xsmall/tree/2a4f614a701367a02d51389039afc998faeda637) checks linked passages against canonical field claims. It drops neutral and contradictory links. These are predictions, not proofs.
4. Mendacium Eval's separate Atlas scorer measures exact field vectors including unknowns, three-way accuracy, decision coverage, false approvals among gold non-approvals, incorrect non-null fields and missed values. Guard replays threshold atoms. Invariance checks threshold decisions. A second implementation enumerates Boolean completions for composite rules. Replay checks model outputs as recorded assumptions. It cannot certify their meaning. Neither PSYOP-Bench nor any human annotation is used.
5. Advancement requires strictly more exact vectors, no accuracy loss, no increase in false approvals or wrong assertions and no coverage loss above two percentage points in **every** family and the public regression. A single failure blocks the proposal. No scheduling job publishes results or modifies code.

## Evidence

The 288 public cases are diagnostics used in design. They are unsuitable for generalization claims. Separate test batches used distinct seeds, registers and policy families. Authors could inspect the generator. The cases are now spent and public. Future selection requires a fresh holdout.

|Trial|Public exact|Reserved exact, baseline → candidate|Reason for rejection|
|---|---:|---|---|
|Context and focus|30.2%|Mandatory 50.0 → 76.1%, fallback 48.9 → 76.7%|Fallback coverage fell 4.4 points|
|Filing scope|77.8%|Exactly one 24.2 → 55.8%, unanimity 27.5 → 60.0%|One new public false approval and more incorrect assertions|
|Combined|80.9%|Exception 19.2 → 56.7%, override 14.2 → 48.3%|Two new override false approvals|

**First study** (freeze 55c08df). Across 120 development documents, complete vectors progressed from 71 to 94 to 107. NLI reduced them to 101 and coverage from 72.5% to 70.0% without reducing false approvals. The loop rejected the NLI addition. The selected pair faced 360 new documents with mandatory A AND (B OR C) and fallback A OR (B AND C). It reduced false approvals from 18/203 to 0/203, with a descriptive 95% upper Wilson bound of 1.86%. Coverage declined from 69.7% to 67.2%. The conditional family gate prevented advancement.

**Filing scope** (977bf29). The baseline treated “entered under” as a numeric bound and discarded otherwise correct links. A single-number rewrite restricted to filing verbs produced a large public gain but exposed four wrong assertions on conflicts and repairs. The new 240 cases tested exactly one true predicate and all predicates equal. On unanimity, wrong assertions rose from eight to nine. This is a language-specific heuristic.

**Combined** (13a1f5d, dictionary ablation startup fix f0c36cd). The first attempt stopped at the first public document when the dictionary-only control called a missing encoder. The corrected ablation bypassed embedding normalization and the run restarted before any new test cases. The hybrid combines scope, context and focus. On the public regression, exact extraction rose from 29.9% to 80.9% (descriptive Wilson interval 76.0–85.0%), decision accuracy from 70.1% to 93.1% and coverage from 51.7% to 74.7%. Both had 0/150 false approvals. The scoped dictionary with context reached only 29.5% exact. Thirty-five hybrid decisions were correct despite incomplete or wrong vectors.

The last 240 cases used (A OR B) AND NOT C and A OR (B AND NOT C). Under the exception rule, false approvals fell from 2/96 to 0/96. Under override, they rose from 0/60 to 2/60 (95% interval 0.9–11.4%). One model missed a conflicting outbound-trip count. Another linked the remaining balance to deposits. The pooled count would hide the change in who is affected by each rule. Dictionary-only exact extraction reached 35.0% and 23.3% on these families. The neural hybrid adds measurable recovery in this setting while leaving unsafe errors.

## Limits and reproduction

The ledger holds 4,944 predictions including repeated arms on 1,248 underlying documents (120 development, 288 regression, 840 reserved). The public regression repeats across studies. Domains, wording and patterns repeat even within the new families. Policy structures change how errors matter, not the input to the linker. This tests transfer of a decision pipeline under policy change, not learning new logical operators. Repeated language, a small fixed vocabulary, English-only integer readings, simplified authority, and limited context make this much easier than open-world verification. Paired two-sided sign tests and Wilson intervals in findings.json are descriptive, unadjusted for selection and dependence. No distribution-free safety guarantee follows. Times are median wall-clock milliseconds on a shared CPU, excluding model startup, dictionary preparation, replay and scoring. Arm order is fixed, so do not infer performance superiority from small timing differences.

See the Atlas README in the repository for source revisions, local replay and a complete inference rerun. The dashboard reads a static snapshot from the branch. Nothing changes on production until a maintainer merges.

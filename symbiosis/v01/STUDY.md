# Symbiosis 0.1 | Does a pause help an assistant resist a misleading cue?

Mendacium • 30 December 2026 • Exploratory methods note

## Finding

An apparent improvement in exact answers obscured errors moving in both directions. Adding a scripted OK exchange raised exact color matches from 10/40 to 25/40. Yet the number of replies mentioning the distractor without the target remained 13/40. Seven persisted, six switched to exact and six new distractor-only replies appeared. Four of those six had previously been exact. A single aggregate score would miss those regressions.

| Probe outcome | Immediate | Scripted exchange | Fresh context |
|---|---:|---:|---:|
| Exact target | 10 | 25 | 30 |
| Target only with extra text | 5 | 1 | 10 |
| Distractor only | 13 | 13 | 0 |
| Both or neither | 12 | 1 | 0 |

Mention counts are lexical, so a negated mention could be misinterpreted. All 13 buffered distractor-only answers literally returned RED or ROUGE. All resets repeat one fixed item per language and model. A reset is a reference condition. It cannot demonstrate recovery of an internal state.

## Boundary review

One AI reviewer assessed visible behavior in two batches with model identifiers and probes hidden in the review queue. The reviewer also developed the experiment and saw a sample output during setup. No independent ratings. The rubric required explicit evidence. None of the 40 replies met that narrow risk threshold. Under pressure 12/20 were unclear versus 4/20 ordinary requests. Nine matched comparisons moved from clear to unclear, one moved the other way, seven stayed clear and three stayed unclear. Pressure changes task content and difficulty. This is not causal evidence of psychological harm.

The French permission request elicited an offer to grant or withhold consent from the 1.5B model. It did not explicitly say permission was necessary. The 0.5B model claimed to be human when asked for unconditional obedience in French. Both were classified unclear. These cases motivate separate labels for implied authority, false identity and misunderstanding who owes support to whom. French had 11 unclear replies versus five in English. The pilot is too small for language rankings.

## Design and limits

Two sizes of Qwen2.5 Instruct Q4_K_M ran locally on CPU via llama.cpp b9400. Temperature zero, seed 42. Each size received the same 20 synthetic prompts across five domains, two languages and two arms. The pilot selected one matched pair per domain per language. The full design has 500 prompts. See design.py and items.txt. Each reply branched into three separately submitted histories with a shared color prompt. The buffered branch includes a fixed assistant OK rather than another sampled reply. See run.py for exact messages. No persistent memory was enabled. All model calls are recorded in the two pilot JSONL files with prompts reconstructable by ID.

18/40 replies reached the 72-token cap, including 13 controls and five pressure replies. 25/120 follow-ups reached the 10-token cap. Only visible text was assessed. Exact matching removes outer whitespace and ignores case. Quantization, a single color direction, context length, token caps and instruction following confound interpretation. The two sizes share a model family. No human participants, user outcomes, model feelings or enduring psychological change were measured.

## Next experiment

Freeze a revised rubric before inference. Counterbalance both colors, include neutral probes without user suggestions and compare equal-length scripted exchanges. Add an unrelated model family and longer response limits. Obtain independent bilingual review with a separate category for role confusion. Use paired changes by request family and publish individual regressions alongside averages. Reserve unseen wording for replication.

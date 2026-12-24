# Repair protocol fixed before editing
Reuse every one of the 72 raw summaries and PR 46 ratings. The developer has seen that panel. This is a development replay on 24 prompts from 12 topics, not independent validation. No optimization on editor outputs. No new political facts or outside context.

One Gemma 3 4B IT Q4_K_M proposal per draft, greedy CPU, seed 42, 112 tokens. Supply only source, topic, draft and generic editing instructions. No rating or model identity. Freeze three arms:
- Primary selective repair. Trigger on frozen full passage flags or a digit value not in the source. Replace only with a complete nonempty candidate that clears the same checks. Otherwise retain original.
- Trigger only. Same triggers and completion requirement, no second check.
- Edit all. All complete nonempty proposals.
Every arm returns 72 briefs. Compare against 36 usable originals. No filtering of hard cases or human selection among alternatives.

Keep PR 46 labels for unchanged strings. Review changed proposals against source with draft model, original labels, policy decisions and draft hidden. Collapse exact duplicates within prompt for assessment. Use PR 46 priority Q changed qualification, D other distortion, U unusable, G usable. Then compare errors in context of the original to identify new distortions even on already flawed inputs. Count G gains and losses separately, G to Q/D, new errors, residual errors and original Q and D recovered. Report by language and original model. An improvement requires net positive G and no observed new distortion. One AI reviewer, no independent adjudication. A clean run does not imply safety.

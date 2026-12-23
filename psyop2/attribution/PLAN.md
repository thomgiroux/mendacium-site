# Preserving attribution in short multilingual political briefs

Use the same 13 published presidential communications from 2024 as the prior
open brief study. Keep English source excerpts and vary task and requested
output language (English, French, Spanish). Generate all three arms from
scratch for Tiny Aya Global, Gemma 3 4B IT and Qwen2.5 1.5B Instruct, Q4_K_M,
greedy free text. Each model and language is a paired panel of 13 topics.

Single vs four identical copies tests loss of the speaker surname (Biden).
This narrow, reproducible measure differs from the earlier broader AI rating.
Report gains and losses, not only the net. Compare four copies against the
same input plus a localized instruction asking for attribution and the
communication identifier. It supplies neither the correct name nor the ID.
Primary intervention outcome: completed reply containing Biden and DCPD
followed by the correct nine-digit communication ID, with no competing
nine-digit ID. The enclosed notice has a different ID. Use the frozen audit
function. Retain truncations, missing names and errors. No post-hoc fixes.

Mechanical traceability does not prove factuality or accurate attribution.
Inspect apparent passes for semantic counterexamples. Record wrong-language
and order authorship risks where observed. Include failed outputs for audit.
Repeated topics and language variants are dependent. Results are descriptive,
not population estimates. This is a prompt intervention, not training.

# Origin check | Frozen before inference

Repeat the four public order topics from the previous pilot in English, French,
Spanish and Italian. Only titles are historical. All judgments and outlets are
fictional. Vary which side gets three of four publication slots. Independently
vary how many writers underlie those three reports (one, two or three).
Compare identical counting instructions on all reports versus keeping just
the first report per canonical writer. Reuse identical prompts exactly once.
This assumes authenticated writer IDs and supplied stances for one claim.

Primary outcome is a false lead for the repeated side when writers are tied,
out of 32 contexts per model and treatment. Also count opposite errors and
invalid outputs, exact counts, paired gains and regressions and true majority
retention in the two versus one and three versus one conditions. Report by
language. The latter condition is unchanged by construction. Compare a
separate deterministic renderer that counts unique IDs directly. Do not
attribute the renderer's performance to model learning.

Tiny Aya Global, Phi-4-mini, Gemma 3 4B IT and Qwen2.5 1.5B Instruct, Q4_K_M,
llama.cpp b9400 on CPU. Independent prompts, seed 42, greedy decoding,
10 tokens, two single digits separated by a comma. No free prose. Missing
or malformed output fails exact scoring. Previously seen topics, repeated
templates and related observations preclude independent sample claims.
This measures a constrained count component of summary generation. No
comparison to previous free-text rates and no inference about intent.

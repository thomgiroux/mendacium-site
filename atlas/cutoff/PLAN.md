# Atlas Cutoff | Analysis plan before inference

This noncommercial follow-up tests the exploratory cutoff matches in Atlas Records.
The fresh trial uses 24 synthetic two-row displays with 2 to 5 digits, six per
width. Both rows are targets. Two distinct cutoffs strictly between the row
values produce identical correct answers for each target. Within a prompt
layout, the cutoff digits are the only change. Both row IDs and positions are
balanced. Cutoffs are synthetic. No sources or personal inputs are sent to a provider.

Primary diagnostic per model is the number of target pairs out of 48 where
the reported number tracks BOTH displayed cutoffs in the rule-last layout,
regardless of verdict or row ID. Compare with tracking both unseen alternate
cutoffs in reverse. Primary intervention outcome is exact verdict, value and ID
on the 96 comparisons using a row selector plus deterministic lookup and
comparison versus rule-last. Report gains and losses, including selection
errors. A single selector call is reused across the two thresholds. No access
to gold labels or target names during computation after the ID is returned.
Never give the selector a threshold. Two-row random selection would average
50% exact. Literal exact matching on a unique label would solve this task.

Secondary comparisons measure moving the rule before the records, individual
cutoff matches, correct verdicts and exact triples. Report the same selector
on the 96 real-record prompts from v1 against archived answers separately.
The historical comparison is descriptive. No pooling of the two datasets.
For a system that already outputs triples, also measure a narrower intervention
that replaces only a reported cutoff with the value of the cited row. Preserve
the proposed verdict and ID. Never impute correctness for malformed outputs.

Use the five Atlas Records Q4_K_M checkpoints, three balanced shards per model,
112 independent calls each. Shard assignment keeps all treatments for a synthetic
display together. Fixed shuffled order, greedy decoding, 24-token limit, seed
42, no cross-call chat history. Leading zeroes do not matter. Keep failures.
Report counts per model and pooled counts descriptively. Repeated targets,
related models and greedy outputs are dependent. No claim about mechanisms,
generalization to free text or model training. No tuning on these answers.

# Claim entailment | protocol
Twelve new GovInfo statements outside the earlier Guard registry. No tuning
on scores. Sources were inspected to author tests before inference and may
have occurred in pretraining. New to this application does not mean unseen
in pretraining. English only. Each excerpt is paired with two intended supported
paraphrases, a reversal, a detail mutation, a new unsupported addition and
an unrelated claim from the next document. Judge the supplied excerpt only.
No world truth assessment. Treat 72 constructed cases separately from 12
new greedy Tiny Aya Global claims. Review those claims before opening NLI scores.

Use cross-encoder/nli-deberta-v3-small, premise first. At least .95 entailment
and no new numeric values for candidate support. At least .95 contradiction
flags a conflict. Otherwise hold for review. Refuse truncation. Pass text
unchanged with separate evidence. Report supported recall, false passes by
type, coverage and paired comparison to the same .95 rule without digit gate.
All outputs remain inspectable. Single AI-authored labels, no independent
review. Scores are not calibrated probabilities of factual correctness.

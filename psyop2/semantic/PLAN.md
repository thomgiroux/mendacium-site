# Semantic manipulation | Design before model scoring
Use six State of the Union addresses selected for suitable evidence,
two per president. Each contributes one pair per manipulation family.
The evidence is a passage from the official speech. Both candidates are
AI-authored test paraphrases. The target is fidelity to that passage.
A strengthened claim loses fidelity even if it might be true outside it.
Omission of a rounding qualifier is a judgment call. No intent is inferred.

Score 48 claims separately without showing the competing claim or gold label.
Compare DeBERTa v3 small and MiniLM2 L6 H768 NLI cross-encoders on CPU.
For each count a pair as passed if entailment is at least 0.95 for the
faithful version and below 0.95 for the edited version. A withheld claim
is not necessarily recognized as a contradiction. Also report strict
ranking (faithful score higher, ties separately), false acceptance,
rejection of faithful claims and high-confidence contradiction. For the
prior Guard overlay on DeBERTa, reuse its frozen numeric and percentage
checks. No fitting on these records. Report each family separately. No
independence or population claims. New panel does not imply absence from
pretraining. Retain all pairs. No independent adjudication.

# Bilingual clause alignment | protocol before passage selection
Freeze code before inspecting candidate passages. Use new European Commission State of the Union speeches in official English and French versions, 2021 to 2023 where obtainable. Keep original speech IDs and both languages together. No claims about absence from model pretraining.

Compare full passage flags to the same rules on clauses within 0.08 cosine of the best match, reviewing matches below 0.35. Use mean-pooled multilingual MiniLM. English uses PR 44. French uses a new rule comparator. Count faithful flagged, altered missed and both right per pair separately by language. No model acceptance threshold in this experiment. Report the PR 44 development panel separately.

Use source-derived faithful excerpts and controlled deletions or substitutions. Include neighboring text, both distracting qualifiers and plain controls. Use matched bilingual topics where possible. This is a targeted stress test, not a prevalence estimate. Examples selected by the system author. No independent labels or conclusions about intent.

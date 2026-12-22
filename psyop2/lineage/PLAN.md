# Hidden common inputs · PSYOP-Bench preview

Can two outputs be linked to a shared upstream brief when no source ID is
provided? Twelve fictional claims inspired by public policy topics, each
with four upstream texts. Each family has a common position. A and D
reorder the same details. A and B share one detail. B and C share one.
A and C share none. D is deliberately derived from A and is never a
negative for actual information dependence. This is an input identity
test, not a benchmark for proving editorial independence.

Tiny Aya Global and Phi-4-mini each independently paraphrase all briefs
in English and French. Greedy CPU, 72-token cap, no grammar. All outputs
including truncations retained. Use topics 0–3 for development, 4–11
for evaluation. Do not tune to evaluation labels. Pair every Aya output
with each of four Phi candidates for the same topic and target language
combination (EN/EN, FR/FR, EN/FR, FR/EN). No identifiers, topics, prompt
or parent text as detector inputs. No filtering on fluency.

Primary metric is mean top-one exact-parent retrieval with fractional
credit for ties. Compare random choice (25%), TF-IDF character trigrams,
multilingual MiniLM cosine and a fixed hybrid (60% semantic, 40% lexical,
subtract 0.25 for incompatible nonempty digit sets). For review flags use
the highest recall development threshold with at most 10% false positives
among different inputs, breaking ties toward fewer false positives.
Report precision, recall, same-detail collisions, same- versus cross-language
and number-free performance. Also report retrieval credit when either A or D
is accepted for both. No significance claims. Keep the detector advisory.
Identical evidence can arise independently. Neither a flag nor a low score
establishes provenance, coordination or intent.

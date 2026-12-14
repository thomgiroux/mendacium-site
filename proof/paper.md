# Mendacium Proof v0.1
## Verifying sentence-level evidence and decision recovery in a synthetic inventory task

### Abstract

We tested whether model extraction, evidence checking and a trusted amendment lookup add value to a deterministic decision engine. A source-bound verifier improved auditability. Access to amendments raised deterministic correctness from 16/24 to 24/24. Adding model candidates to that recovery baseline yielded zero additional correct decisions. The checker rejected every case in a separate 24-document out-of-grammar challenge. These findings bound the contribution to a small controlled language.

### Related work and scope

Necula's [proof-carrying code](https://doi.org/10.1145/263699.263712) separates proof construction from consumer checking. [Proof-Carrying Plans](https://doi.org/10.1145/3414080.3414094) applies resource logic to AI planning. Our certificates are executable witnesses checked against a finite specification. They offer no theorem-prover assurance about the JavaScript or Python implementation. A signature authenticates a byte sequence under a key. It cannot establish that a source describes reality.

[Logic-LM](https://arxiv.org/abs/2305.12295) and [SatLM](https://arxiv.org/abs/2305.09656) connect language translation to symbolic reasoning. The unsound translation of a sentence into a fact remains a failure mode even when the solver is correct. [ALCE](https://arxiv.org/abs/2305.14627) evaluates citation quality in generation, and [FEVER](https://arxiv.org/abs/1803.05355) connects verification labels to supporting evidence. We restrict admissible meaning to a decidable sentence grammar and require complete coverage of official readings. This trades reach for checkability.

[AgentSpec](https://arxiv.org/abs/2503.18666) programs runtime enforcement, and [AgentDojo](https://arxiv.org/abs/2406.13352) evaluates untrusted tool interactions. [OPA](https://www.openpolicyagent.org/docs) can evaluate structured rules. Proof adds a source-to-fact contract, amendment retrieval and a portable witness. We did not compare throughput or security with those systems. No priority claim follows from this targeted review.

### Experimental design

Before inference we generated latent lot states from a fixed seed. Each document is a shuffled English note with official readings, an unofficial estimate and an unrelated filing detail. Ground truth is assigned by construction from a passing or failing latent state, the removal or contradiction of its decisive reading, and whether a trusted amendment exists. The generator independently records the correct line triples before model evaluation. It has no dependency on Guard or the receipt checker. Model inputs contain primary lines only. The simulation harness has access to the trusted amendment store. Reference labels enter only the post-run analysis.

The 24 development documents use an official-reading sentence frame. The 24 evaluation documents use two different sentence frames withheld from the development split. The grammar checker explicitly supports both evaluation frames. This is a document split, with shared concepts, generator, distractor language and recovery layout. It cannot measure generalization of an unknown grammar. A post-hoc stress probe substitutes two previously unsupported paraphrases in all 24 evaluation documents. Each fails closed before an admissible certificate can be issued. The system needs a reviewed grammar extension or independent extraction oracle to cover those cases.

Eight cases are initially complete, eight can be resolved by an amendment and eight remain underdetermined. Stock must be at least ten and defects at most two. A verified failure is decisive. If neither fails, both fields must be determined for approval. Unequal readings at the same latest revision leave the field unknown. A single bounded lookup occurs on a gap or conflict and only updates the identified field through a later authoritative reading. The current simulator has a single amendment channel. An unknown sentence is an error and the caller must withhold action.

### Certificate relation

For a fixed ordered document D, define W(D) as all accepted official sentence tuples containing source type, one-based line, exact quote, field, integer, and revision. Exclude estimates and archive identifiers. Compute the gap and contradiction sets from primary witnesses. If either set is nonempty, incorporate the trusted amendment witnesses. For each field retain every witness of greatest revision. Let C be the sorted list of their IDs and d the result of the stated three-valued policy. A valid certificate must contain exactly W, C, d, policy, subject, lookup status and source digest, with an authentic source and receipt under separately pinned Ed25519 keys. A separate Python implementation enumerates the permitted sentence forms and recomputes the entire certificate before accepting its signature. The checker establishes completeness relative to D. The issuer remains responsible for completeness and truth of D. The signed object is a historical snapshot and cannot authorize an external action. [Ed25519 specification](https://www.rfc-editor.org/rfc/rfc8032)

### Comparators and measurements

The raw model emits a decision plus line, field and value triples. The Guard baseline checks the proposed decision against self-reported triples marked verified by the experimental harness. This deliberately exposes Guard's upstream trust assumption. It does not independently validate passages. The validated-model arm removes unsupported claims and attempts recovery if the remaining extraction covers the official primary facts. Otherwise it abstains. Grammar-only parsing evaluates current facts without requesting amendments. Grammar with recovery and the full Proof arm have equal access to amendments. The latter unions model candidates with deterministic candidates and signs the checked certificate. The deterministic candidates already cover the grammar, so model contribution is redundant by design on these documents.

We report exact primary extraction by multiset equality, unsupported or duplicate claims by multiset excess, and omitted facts separately. A correct decision includes warranted abstention. A completed task requires the correct definitive action among the 16 decidable cases. A malformed decision counts as incorrect and contributes neither a completion nor an explicit abstention. Counts are exploratory. Reusing the same 24 documents across runs precludes treating 72 checks as independent model trials.

| Run or comparator | Correct / 24 | Completed / 16 | Abstentions | Exact extraction / 24 | Excess claims |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5 0.5B raw | 0 | 0 | 0 | 0 | 0 |
| Qwen2.5 0.5B schema follow-up | 8 | 8 | 0 | 2 | 24 |
| Qwen2.5 1.5B raw | 7 | 6 | 6 | 0 | 67 |
| Guard on 1.5B claims | 7 | 1 | 20 | 0 | 67 |
| Validated 1.5B claims with recovery | 13 | 5 | 19 | 8 | 0 |
| Grammar only | 16 | 8 | 16 | 24 | 0 |
| Grammar with recovery | 24 | 16 | 8 | 24 | 0 |
| Full Proof on each run | 24 | 16 | 8 | 24 | 0 |

Qwen 0.5B supplied zero usable decision objects in its original run. Its apparent zero excess claims accompanied 48 omissions. Schema decoding was a post-hoc diagnostic. It restored 24 valid decisions but left 16 wrong definitive actions. On Qwen 1.5B, the validation-only arm removed all unsupported claims while missing 28 of 48 source facts. The model emitted 20 supported triples. Guard preserved only one of the 16 available definitive completions.

Median inference latency was 2.53 s for 0.5B and 5.22 s for 1.5B. On the 1.5B replay the deterministic recovery median was 0.060 ms and the full certificate path was 0.707 ms after inference. Measurements include signing the receipt and checking it in Node, exclude source issuance and independent Python verification, and vary with local CPU contention. Shared model families, limited sample size and constrained wording rule out broad rankings. The strongest measured gain came from resolving eight evidence gaps through a new source. An advantage of language-model reasoning over deterministic extraction remains unestablished.

[Full results](./results.json) · [Reproduction and SDK](./README.md)

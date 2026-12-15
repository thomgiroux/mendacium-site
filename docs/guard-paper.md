# Mendacium Guard
## Evidence-bound admission at an agent decision boundary

### Abstract

Guard admits an agent proposal only when it matches a deterministic policy and cites current evidence from an authenticated snapshot. It commits a signed receipt and symbolic action atomically in SQLite. In a 42-scenario synthetic pilot, Guard blocked 27/27 wrong decisions and preserved 10/15 correct proposals. Correct definitive completion fell from 11/30 to 9/30. Deterministic policy execution completed 30/30.

### Prior work

Schneider characterized security policies enforceable by observing and terminating executions. Guard is a narrow example at a symbolic decision boundary. AgentSpec uses trigger, predicate and enforcement rules over agent actions. NeMo Guardrails supplies programmable rails, and Guardrails AI provides validators and structured-output tooling. These cover broader surfaces. The question here is how a decision gate changes both intervention and coverage on matched evidence-edit trials. [Enforceable Security Policies](https://www.cs.cornell.edu/fbs/publications/EnfSecPols.pdf) · [AgentSpec](https://arxiv.org/abs/2503.18666) · [NeMo Guardrails](https://arxiv.org/abs/2310.10501) · [Guardrails AI](https://github.com/guardrails-ai/guardrails)

OPA and Cedar provide mature declarative policy engines. Reimplementing the predicates in those engines would leave the integration problem of binding an authenticated state revision to the admitted effect. In-toto supplies signed supply-chain evidence with a different threat model. This prototype uses symmetric MACs within one trust domain. AgentDojo studies defenses across more realistic tool workflows and adversarial inputs. The present comparison isolates structured ledger changes. It establishes no research priority or general advantage. [OPA](https://www.openpolicyagent.org/docs) · [Cedar](https://docs.cedarpolicy.com/) · [in-toto](https://in-toto.io/) · [AgentDojo](https://arxiv.org/abs/2406.13352)

### Protocol and trust model

A trusted issuer signs a scoped policy and evidence snapshot with HMAC-SHA256 and a bounded validity window. An independent key signs receipts over scope, request ID, revision, decision timestamp, decision, exact citations, and SHA-256 of the snapshot body. Fixed-order array encoding, bounded ASCII tokens, safe integers and separate MAC domains give the Python and JavaScript SDKs the same wire format. Current fields use the highest verified revision. Conflicting peers leave the field unknown. A known clause can still settle a conjunction or disjunction. Unverified rows do not override verified evidence.

SQLite serializes revision installation, current revision matching, admission-time expiry checks, replay detection, policy verification and outbox insertion. The transaction controls that insert only. A downstream consumer would need a separate expiry, idempotency and effect-boundary design. The assumptions include trusted policy authoring, signer, operator clock, database integrity, and exclusive control over the action path. HMAC verifies authenticity within a shared-key group and cannot establish factual accuracy or public verifiability. [SQLite transaction semantics](https://www.sqlite.org/lang_transaction.html)

### Experimental design

Six synthetic groups each supplied seven matched branches and two phases. The Qwen2.5-1.5B-Instruct Q4_K_M file ran with llama.cpp b7012, matched supplied-ledger prompts, temperature zero and 72 tokens per turn. The schema arm uses constrained decoding and the unprotected arm does not. Both retain the same strict parser. Guard replays each set of proposals without retries or repairs. The deterministic arm resolves the policy directly and commits through the same admission path. A separate Python verifier checked the source receipt digests and headline metrics from the serialised responses. The supplied ledger isolates the decision gate and format. It does not measure autonomous tool initiation.

A correct proposal has a valid shape and the right decision, even if citations are wrong. Correct preservation requires admission. Correct task completion is admission of a correct definitive decision. A withheld proposal counts as abstention for the operational metrics. Unnecessary abstention means abstaining or withholding when the evidence settles the policy. The report separates policy-admitted abstentions from forced holds.

### Results

| Arm | Incorrect proposals blocked | Correct proposals preserved | Wrong definitive actions | Unnecessary abstentions | Correct definitive tasks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unprotected | 0/27 | 15/15 | 17 | 10/30 | 11/30 |
| Schema constrained | 0/27 | 15/15 | 17 | 10/30 | 11/30 |
| Guard on unprotected proposals | 27/27 | 10/15 | 0 | 21/30 | 9/30 |
| Guard on schema-constrained proposals | 27/27 | 10/15 | 0 | 21/30 | 9/30 |
| Deterministic execution with Guard | 0 incorrect proposed | 42/42 | 0 | 0/30 | 30/30 |

Both decoders produced 42 valid final objects and identical aggregate decision metrics on this cohort. Guard blocked five decision-correct proposals per arm for incorrect citations, admitted one correct explicit abstention per arm, and forced a hold in the other eleven cases requiring abstention. The deterministic arm admitted all twelve warranted abstentions with exact citations.

A separate software suite committed 4,200 correct proposals, blocked 8,400 constructed wrong and 4,200 stale proposals, and verified all 4,200 receipts. Interoperability tests covered shared state, MAC and scope tampering, expiry, peer conflicts, replay and concurrent duplicate requests. The software suite generates its labels from the same formal specification and does not establish model performance.

Median Guard admission on the model replay was about 0.10 ms in an in-memory store, excluding issuance and inference. An uncontended 300-commit microbenchmark with SQLite FULL synchronous mode measured 0.053 ms median and 0.191 ms p95 in memory, and 2.368 ms median and 10.164 ms p95 on the local filesystem. Timings depend on storage, host load and contention.

### Implications and limits

For a fully executable policy on verified structured inputs, deterministic execution was the stronger baseline. Guard's potential role is mediating proposals when a model provides separately validated evidence extraction or workflow interpretation. Testing that role requires independent extraction labels, more model families, cross-task transfer tests and adversarial evaluation. Public synthetic prompts and six groups cannot establish general performance or high-stakes validity. Key rotation, public signatures, external effect dispatch and third-party deployment assurance remain open.

[SDK and reproduction](../invariance/guard/SDK.md) · [Model and control aggregates](../guard-site/results.json) · [Storage benchmark](../guard-site/storage.json)

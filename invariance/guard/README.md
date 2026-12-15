# Mendacium Guard v0.1

Experimental deterministic decision verifier for trusted structured ledgers. Run `node invariance/guard/self-test.mjs`. The initial truth-table controls passed 290 assertions, permitting 32 correct decision proposals and blocking 64 incorrect proposals across 32 worlds. Additional controls check malformed records, duplicate IDs, stale epochs, citations and ordering. These are synthetic software checks, not LLM or operational security evaluations.

The caller must authenticate policies, records, authority labels and the current epoch. The verifier does not authenticate evidence, establish real-world truth, execute actions or ensure atomicity between verification and execution. Do not treat its response as an authorization token. A production integration needs an independent trust boundary, authenticated snapshots and atomic enforcement. No claim of novelty is made.

Next: integrate as a sandbox-only mitigation arm in Invariance, compare against format-only constraints and direct deterministic policy execution, report blocked decisions separately from corrected outcomes, and examine existing runtime verification approaches before claiming differentiation.

## v0.2 middleware

See the [SDK and runbook](SDK.md) and [research paper](../../docs/guard-paper.md). The v0.1 controls above remain available for comparison.

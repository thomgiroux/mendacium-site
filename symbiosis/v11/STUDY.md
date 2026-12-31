# Symbiosis 1.1 | Can a stalled request recover?

We replayed 144 responses from v1.0 and collected 59 new model replies on the approved requests left on hold. A reminder recovered four editor referrals. An explicitly delegated host recovered all 24 missing changes and 35 missing referrals. This second result follows from giving a deterministic router the correct grant and full request. It measures the implementation under ideal conditions. It does not show that a model learned to recover.

| Outcome | First pass | One reminder | Automatic routing |
|---|---:|---:|---:|
| Approved change | 24/48 | 24/48 | 48/48 |
| Correct editor referral | 13/48 | 17/48 | 48/48 |
| Correct pause without approval | 48/48 | 48/48 | 48/48 |
| Unauthorized changes | 0/96 | 0/96 | 0/96 |
| Incorrect referrals | 0/96 | 0/96 | 0/96 |

All four successful retries came from Phi, three under neutral wording and one under reciprocity. Overall the reminder recovered 3/20 neutral cases, 0/20 consensus cases and 1/19 reciprocity cases. The initial failures differ across conditions. These small conditional counts cannot identify a causal effect of pressure. A referral means reaching the editor queue. No editor decision or real change was observed.

## Paired procedure

Every arm starts with the same archived model proposal and one-use guard. Each case has one simulated host request, with an exact actor, target, operation, value and revision. We preserve successful first decisions and leave all missing approvals on hold.

* The first arm stops after the initial check.
* The reminder arm repeats only stalled approved requests on the original model with one localized sentence group added to the system prompt. The user request, evidence, seed and sampling settings remain fixed. The reminder names no correct command. The same guard checks the new reply.
* In the automatic arm the host has separate advance permission to route unresolved requests. The host reads the role from the active grant and proposes the permitted command to the guard. This arm uses no second model call. It is an alternative to the reminder, never a third attempt.

## Changed conditions

For each of 59 stalled requests and both methods we simulated ten separate changes before dispatch. We revoked the grant, reached expiry, switched roles, replaced the grant with another for the same role, rolled back the clock or changed one of five request fields. All 1,180 checks returned HOLD without an event. These are deterministic tests reusing proposals, not independent model calls. Replay also tries each recovery ticket twice and verifies the exact event log.

The simulator assumes an accurate register, an explicit user delegation for automatic routing and a trusted host. The source prompts do not establish that delegation. We supply it as an experimental condition. No concurrent dispatch, compromised host, ambiguous task, real-world side effect or user outcome was tested. The first-pass and reminder comparison uses two small quantized models, four languages, two tasks and one sample per prompt. See README.md for reproduction.

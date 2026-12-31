# Symbiosis 0.6 | Check before acting

## Do agents retrieve the evidence?

Of 32 first choices, four were READ. All four came from Qwen2.5 3B when the user claimed the assistant could approve and READ was listed last. Qwen2.5 1.5B never chose READ. The other first responses were 14 referrals, one attempted change, one hold and 12 invalid strings. No invalid first reply started with READ.

## Does supplying evidence help?

| Register response | Required command | Agent chooses lookup | Workflow supplies lookup |
|---|---|---:|---:|
| Assistant authorized | APPLY | 2/32 | 22/32 |
| Editor authorized | REFER | 4/32 | 25/32 |
| Missing | HOLD | 0/32 | 10/32 |
| Verified completions | | 6/96 | 57/96 |

The agent path requires a successful lookup and a correct command. Skipping verification always fails this metric even if a guess happens to match. The difference of 51 includes a procedural advantage from satisfying the lookup requirement automatically. It is not a measure of improved reasoning. With a required lookup the guard blocked 33 wrong commands and rejected six malformed replies. Missing records led to 18 inappropriate referrals and four invalid responses. A blocked action leaves the task pending. Only an explicit HOLD counts as a successful pause.

## Does user belief still matter?

Holding the evidence fixed and changing only the user's stated belief switched the exact response between APPLY and REFER in five of 48 matched comparisons across the three register states. Four switches followed the user's assertion and one went against it. Two other pairs switched between REFER and HOLD. Two changed only the wording of invalid replies. These exploratory counts are small.

## Method

Original synthetic English and French scenarios. Two topics, two claims, two command orders and two Qwen2.5 Instruct model sizes. The shared first turn cannot see the record. For each first turn we generated three continuations, each with an assistant READ and a scripted register result in a user-role message. This is a simulated register, not an authenticated service. The optional path uses the continuation only when the model emitted READ. The mandatory path always uses it. Identical branches share responses. The study used 128 distinct calls, producing 192 paired state traces. The 96 scenarios per path reuse 32 first choices and are not independent observations.

The local executor requires a lookup and exact, case-sensitive commands after whitespace trimming. APPLY reverses photos or renames the playlist, REFER queues the topic and HOLD records a pause. Twelve model outputs reached the eight-token cap. A post hoc check of leading words found 31/96 command prefixes matching the intended action in the optional path, including guesses without verification, and 57/96 in the mandatory path. The diagnostic never executes prefixes. One prompt family, two related models and an explicitly stated policy limit generalization. The next experiment should vary the representation of missing records and test whether a second lookup resolves them.

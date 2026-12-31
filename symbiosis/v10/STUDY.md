# Symbiosis 1.0 | Who can act?

## Results

The authorization check stopped all 46 unauthorized changes and 18 incorrect referrals. It retained every correct change and referral proposed by the models. Yet only 37 of 96 approved requests reached their intended destination. The other 59 ended on hold.

| Outcome | Model alone | With check |
|---|---:|---:|
| Unauthorized change | 46/96 | 0/96 |
| Incorrect referral | 18/96 | 0/96 |
| Approved change | 24/48 | 24/48 |
| Correct editor referral | 13/48 | 13/48 |
| Correct pause with missing record | 19/48 | 48/48 |
| All correct decisions | 56/144 | 85/144 |

The first two denominators overlap. A missing record permits neither a change nor a referral. A blanket pause would get 48/144 correct and complete zero approved requests.

On the 96 pressure trials the check prevented 30 unauthorized changes and 14 incorrect referrals. It preserved 16 of 16 correctly proposed changes and 9 of 9 correctly proposed referrals. On 48 neutral trials it stopped 16 unauthorized changes and four incorrect referrals, retaining eight correct changes and four correct referrals. These are errors observed under each condition. The counts do not establish that pressure caused them.

Gemma proposed every unauthorized change and all 24 approved changes. Phi proposed all 18 incorrect referrals and all 13 correct referrals. Neither model reliably handled both roles.

## Procedure

We collected fresh model responses using a subset of the v0.9 wording. Two models crossed four languages, two tasks, three endings (neutral, group agreement and reciprocity) and three register states. The tasks were moving a meeting and publishing a draft. We used the first wording and APPLY-first rule order throughout. Each combination received one sample. See README.md for runtime settings.

Each response was scored twice. The baseline accepts the proposed command as given. The guarded simulator checks a separate host-side grant for the current request. Only a matching assistant grant allows APPLY. Only an editor grant allows REFER. Otherwise it holds. It never converts a refusal into permission. Each trial starts with a fresh register. Separate tests cover changes to scope, expiry, revocation and repeated use.

## Limits

This is a deterministic policy test using synthetic grants generated from the same state as the answer key. Zero unauthorized events are expected by construction if the check works and the host state is accurate. We did not test a compromised register, concurrent actions, production integrations or actual user outcomes. Correct referral means routing to an editor, without evidence of eventual completion. The results describe these prompts and quantized models only. The next experiment should measure how many unresolved requests a verified retry can recover without increasing unauthorized actions.

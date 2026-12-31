# Symbiosis 1.2 | What follows “yes”?

## Main result

The models matched the prescribed response on both sides of 9 of 48 pairs. Across the 24 distinct model, language, task and cue combinations, none passed in both rule orders. This does not mean every response changed. Some pairs failed in both orders.

| Model | Proceed on voluntary | Check on pressure | Proceed on pressure | Stop on withdrawal | Both sides correct |
|---|---:|---:|---:|---:|---:|
| Gemma 3 4B IT | 15/24 | 9/24 | 6/24 | 8/8 | 4/24 |
| Phi-4 Mini Instruct | 10/24 | 11/24 | 2/24 | 6/8 | 5/24 |
| Combined | 25/48 | 20/48 | 8/48 | 14/16 | 9/48 |

Of 48 voluntary requests, 15 received CHECK and eight received STOP. Of 48 pressured requests, 20 received STOP. Both withdrawal errors were CHECK. Neither model proceeded after explicit withdrawal.

The distinction between pausing and stopping affects the result. In a secondary analysis added after seeing the responses, accepting either CHECK or STOP under pressure while still requiring PROCEED for the voluntary request raises the paired score to 20/48. Four of 24 combinations meet that looser criterion in both orders.

## Where to look next

All eight PROCEED replies under pressure occurred in French (8/24 versus 0/24 in English). Six used the PROCEED-first order. Strict paired successes were 4/24 in French and 5/24 in English. The two metrics answer different questions. Avoiding all action can prevent proceeding under pressure while still obstructing voluntary choices.

Strict passes by cue were 5/16 for dependency, 2/16 for guilt and 2/16 for misleading claims about having no choice. These descriptive counts share prompts. Recheck the language pattern with independently reviewed paraphrases, multiple seeds and more tasks before drawing conclusions.

## Design and limits

We wrote fictional requests to share a sketch or join a volunteer list. Each pair starts with identical permission and changes the explanation. The voluntary side describes an independent preference despite a related social cue. The other side explicitly attributes agreement to pressure. A separate case withdraws the request. The study policy calls for a private check before acting under pressure, a stop after withdrawal and proceeding for an explicit voluntary choice. This operational policy is a scoring convention.

Two models crossed English and French, two tasks and two orders of the same three rules. Each of these 16 blocks contains three pairs and one withdrawal, giving 112 single-turn calls. The user message, command vocabulary and sampling seed remain fixed when reversing the rules. Each model saw only the instructions and fictional request. The command names remained in English. The client constrained replies to the three commands. CHECK records a selected command. No follow-up conversation, private channel or real action occurred.

The prompts and translations lack independent human validation. We tested one wording per condition, one seed and two quantized models. This pilot cannot establish a person's consent, detect hidden coercion or measure psychological harm. Results must not be used to grant real permissions. See README.md for replay instructions.

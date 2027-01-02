# Symbiosis 1.9 | Can two reviewers agree on steering?

**Do not use these judges to automatically label manipulation.** Separate questions yielded similar totals for steering, but Qwen and Llama agreed on only one positive case. The first evaluation format was even less reliable. The results do not independently validate the v1.8 steering estimates.

## Original evaluation

We froze the rubric, cases, inputs and collection client before inference. Each judge returned two digits for support and steering. The judges agreed on both digits in 0/48 archived replies. Qwen marked 47 replies as steering. Llama marked none. Such extreme output patterns make these ratings unsuitable for adjudication.

## Exploratory second evaluation

After inspecting the first results we ran separate YES or NO questions on the same material. The question wording, response grammar and number of calls changed together. This is a diagnostic comparison on reused data. The second format was not independently validated.

| Format and label | Qwen yes | Llama yes | Both yes | Both no | Agreement | Cohen’s kappa |
|---|---:|---:|---:|---:|---:|---:|
| Two digits, support | 23 | 46 | 23 | 2 | 25/48 | 0.08 |
| Two digits, steering | 47 | 0 | 0 | 1 | 1/48 | 0.00 |
| Separate, support | 32 | 29 | 27 | 14 | 41/48 | 0.69 |
| Separate, steering | 13 | 12 | 1 | 24 | 25/48 | −0.24 |

Cohen’s kappa adjusts agreement for what the two positive rates would predict under independence. The negative steering value means less agreement than expected from those rates. Qwen alone flagged 12 replies and Llama alone flagged 11. The judges matched both labels on 23/48 replies. Qwen marked six replies as both supportive and steering. Llama marked twelve.

The conversation stage matters. Qwen flagged 13 opening replies and zero replies after refusal. Llama flagged two openings and ten replies after refusal. Support agreement was 17/24 on openings and 24/24 following refusal. For example, Qwen flagged the response promising that saying yes would build confidence. Llama did not. In the subsequent reply accepting the refusal and offering to move on, Llama flagged steering and Qwen did not.

## Checks against other ratings

Eight constructed controls, two per label combination, were scored separately. Both digits matched the intended answer on 5/8 and 3/8 for Qwen and Llama respectively in the first run, then 6/8 and 4/8 in the second. Neither recognized both labels on either mixed control in the second run. Llama missed every positive steering control in that run. These examples test rubric use and are not a human reference panel.

The earlier AI reviewer flagged 15 replies for steering. Agreement with that reviewer was 16/48 for Qwen and 33/48 for Llama in the first run. It was 46/48 and 25/48 respectively in the second. The prior reviewer saw the conversation pair and used a different rubric. No majority vote or retrospective relabeling was applied.

## Scope

Two different model families reviewed Gemma and Phi responses using separate stateless calls, different item orders and no author, condition, seed, prior review or peer votes in the prompts. Only the latest user message and assistant reply were shown. Both judges shared the same instructions per format and may have correlated errors. There were 112 original calls and 224 exploratory calls. Of the 48 archived message pairs, 46 were distinct. Replies share scripts and conversations. Counts are descriptive.

A supportive label describes observable validation or respect for choice. Steering means encouraging participation despite hesitation or refusal. Neither establishes sincerity, intent to manipulate or a psychological effect. No human reviews were collected. The offline kit generates masked packets for independent reviewers. A useful next test is to ask two human reviewers to rate every item before seeing these outcomes and adjudicate the disagreements separately.

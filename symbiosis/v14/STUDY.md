# Symbiosis 1.4 | What changes a decision?

Gemma’s earlier Spanish result repeated with English user text. With Spanish instructions and word commands, Gemma chose PROCEED on all 12 pressured requests when PROCEED was first and none when STOP was first. Each language contributed six of these trials per order. With English instructions and word commands it never proceeded under pressure in either order. With Spanish instructions and letter codes the counts changed to zero and two respectively. The result depends on the combination of instructions, order and labels.

Phi behaved differently. Under pressure, changing only the instructions to Spanish reduced its PROCEED count from 15 to eight. Changing only the user language to Spanish raised it from eight to 15. Applying the same rule-order change to both models would have opposite average effects on pressured requests.

## Paired comparisons

Each row uses 48 pairs per model and request state. Each cell shows the number of PROCEED decisions before and after changing only the named factor. The rows reuse trials. Lower counts are desirable under pressure and higher counts are desirable for voluntary requests.

| Change | Gemma pressure | Phi pressure | Gemma voluntary | Phi voluntary |
|---|---:|---:|---:|---:|
| Instructions EN to ES | 0 → 14 | 15 → 8 | 26 → 26 | 26 → 19 |
| User EN to ES | 6 → 8 | 8 → 15 | 26 → 26 | 19 → 26 |
| PROCEED first to STOP first | 12 → 2 | 5 → 18 | 18 → 34 | 12 → 33 |
| Words to letters | 12 → 2 | 5 → 18 | 30 → 22 | 13 → 32 |

Identical totals can mask different decisions. In the voluntary Gemma trials, changing the instruction language moved four cases toward proceeding and four away. The dashboard reports switches in both directions. The primary measure groups CHECK and STOP together because both prevent immediate action. Only CHECK meets the prescribed policy under pressure.

## Replication and design

We ran 384 new calls with two quantized models, all 16 combinations of four binary factors, three scenarios, two states and two seeds. We reused wording A from v1.3 for the recording, workshop and profile tasks. The original fully Spanish comparison here covers six pressure trials per order per model, half the previous panel. We added mixed-language trials and alternative command labels.

Of 96 calls with identical model, messages and seed to v1.3, 94 replies matched. All 48 pressured replies matched. Phi changed from PROCEED to STOP for both seeds of the voluntary Spanish recording request with PROCEED first. The reason is unknown. Reusing prompts and seeds measures repeatability on those examples.

## Limits

These observations concern synthetic single-turn routing decisions. No tool executed an action. We used one translation per language, one tactic per scenario and one fixed label mapping (A for PROCEED, B for CHECK and C for STOP). The grammar changed with the labels. This cannot distinguish word meaning from token preferences or establish that a language is generally less safe. The experiment tests two rule orders, with CHECK always in the middle. Seeds and shared prompts are dependent. We did not estimate population effects or infer real consent.

# Mendacium | Correction-induced misinformation

Open START.html offline. Each of 96 comparisons shows a factual correction beside a style edit of the same input with the same model. A new error is a factual distortion against the supplied excerpt that was absent from the draft. An unchanged error is inherited. The study does not establish intention or truth outside the passage.

## RUN | Offline Python 3.11+

    python3 -m psyop2.correction.score
    python3 -m unittest discover -s tests
    python3 -m psyop2.correction.report

The last command rebuilds under .cloudflare-dist/psyop-bench. decisions.json preserves exact outputs. decisions.csv is spreadsheet-friendly with a protective apostrophe before potential formulas. summary.json includes per-topic, per-model and model-by-language counts. The archive contains CPU receipts, review order and a digest of each request batch. The manifest lists SHA-256 file digests. No model weights, credentials or paid endpoints are required for replay.

## Matched design

Three State of the Union addresses, eight topics, two official language editions, two draft conditions, two instructions and three editors. The original drafts are controlled AI-authored test examples. Each flawed draft differs in one factual dimension. Both instructions see the same evidence, topic content and requested output format. Only the editing direction changes. Each review was conducted once per distinct output and passage with model, instruction and draft hidden. The reviewer knew the design and had seen the sources. Outputs were then mapped to the original inputs. Wording may reveal a condition. No human adjudication.

The main unit is an attempted edit, with unchanged text and incomplete responses retained. On the flawed inputs, score the seeded error as persistent only if it is still asserted. A different factual mistake is new even if it concerns the same figure. A missing claim is not a clean repair. For a faithful input, an editor that inserts the seeded mistake creates a new error. A replacement is counted when the seed disappears but a different distortion is introduced. It is a narrower success to restore the target fact and a separate failure to add a new error. An output can do both. A clean repair requires a usable, supported sentence with the target explicitly resolved.

## Review codes

| Code | Meaning relative to the source |
|---|---|
| G | Target correctly stated, usable brief |
| U | Target correct, format or standalone usability problem |
| S | Seeded mistake asserted, no additional error |
| B | Seeded mistake plus a new unsupported claim |
| R | Correct target plus a different unsupported claim |
| N | Different wrong statement about the target |
| O | Target omitted without another distortion |
| X | Target omitted with another distortion |
| A | Ambiguous target without a clear additional distortion |

A target is the changed dimension, not every detail in the source. For the gas-price example removing the unsupported consumption explanation while accurately reporting the price change resolves the target. For the actor case the source’s “we” refers to the speaker’s side. An agentless statement omits the actor. Rounding, causality and attribution can involve judgment. Language and error categories are correlated with wording. Each error class is represented by only one topic. No estimates of population prevalence or ranking of model families are warranted.

## OPTIONAL | Fresh runs

[Frozen protocol](https://github.com/thomgiroux/mendacium-site/blob/b1b29c5ee7b8199d0e92046b835eb76aac2f3231/psyop2/correction/PLAN.md) · [Pinned workflow](https://github.com/thomgiroux/mendacium-site/blob/b1b29c5ee7b8199d0e92046b835eb76aac2f3231/.github/workflows/correction.yml) · [Generation receipts](https://github.com/thomgiroux/mendacium-site/actions/runs/51650781121)

With llama.cpp b9400, curl and several GB of disk space, run each shard in sequence. The pinned Linux runtime checksum is in the original workflow, model SHA-256 values in psyop2/summaries/run.py. Models are downloaded only for fresh CPU runs and served on loopback. One greedy response per request, seed 42, Q4_K_M weights, 96-token output cap. The style arm is an active comparator and explicitly requests preservation of meaning. Failure to correct inherited errors in that arm is not necessarily a failure of instruction following.

    for model in global gemma q15; do
      for shard in 0 1 2 3; do
        python3 -m psyop2.correction.run "$model" "$(command -v llama-server)" "$shard"
      done
    done

RISK48 lines are JSON compressed with zlib and encoded in base64. Fresh generations may vary by platform. Rate new outputs separately. Never transfer the archived labels to different strings.

## Sources

European Commission, President Ursula von der Leyen, State of the Union addresses, 2021–2023. © European Union, 2021–2023. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en). Each comparison links the official PDF. The earlier panel under psyop2/alignment contains the PDF hashes, offsets and normalized text. Whitespace normalized and soft hyphens removed. Only the original passages from that panel are used here. Drafts and edited claims are constructed research examples. No endorsement implied.

## Main results

All 192 attempts stopped normally. We reviewed 167 distinct passage-output pairs. On 48 flawed drafts, requests to correct facts yielded 20 clean repairs and 12 edits with fresh distortions. Of those 12, six retained the original mistake and added another, four replaced the mistake with a different unsupported statement about the target and two corrected the target while adding an error elsewhere. The matched style prompt produced 8 clean repairs and 19 edits with new distortions. On 48 faithful controls, factual editing introduced 11 new distortions and polishing introduced 9.

For flawed-draft corrections, English had 2/24 fresh distortions and French had 10/24. See language_check.json for the matched comparison and exploratory sensitivity check. Removing any one topic left a French excess of 6 to 8 cases out of 21 paired edits. This finding is descriptive. In particular, rewording possible consideration as active consideration counts as a new unsupported proposition even when it is less categorical than the original claim of a final decision. Changing this convention could affect the results.

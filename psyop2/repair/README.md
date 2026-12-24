# Mendacium | Summary repair

Open START.html to compare each political brief with its source and proposed revision. Run from the extracted kit with Python 3.11 or newer. Replay requires no network, model or API key.

## RUN | Reproduce the evaluation

    python3 -m psyop2.repair.score
    python3 -m unittest discover -s tests
    python3 -m psyop2.repair.report

summary.json contains all policy counts by draft model and language. decisions.json includes the draft, proposal, checks, accepted output, rating rationales and comparison notes. The selective output is checks.output. The use map identifies which arms took the proposal. The report rebuilds in .cloudflare-dist/psyop-bench. The SHA-256 manifest covers all other kit files.

## OPTIONAL | Correct new English or French drafts

Use llama.cpp b9400 and the Gemma 3 4B IT Q4_K_M file pinned in psyop2/summaries/run.py. The script checks the weight digest, launches a temporary loopback server on port 8732 and edits only flagged drafts. Each input line must contain source, draft, topic and lang (en or fr). Use short public passages within the 4096-token context window. A source must be trustworthy and relevant. A returned draft can still be wrong.

    python3 -m psyop2.repair.local /path/to/llama-server /path/to/google_gemma-3-4b-it-Q4_K_M.gguf < example.jsonl

The output includes both the original draft and proposal. The decision field says whether the draft was replaced. A rejected edit retains the original, which should receive human review. The checks are heuristic. They cannot verify which entity a number belongs to, distinguish every regional digit convention or detect all unsupported causes.

## OPTIONAL | Regenerate the study

The frozen workflow downloads the Linux x64 runtime and verifies the archive. With that runtime installed, run the following one shard at a time. The script downloads the pinned weights if absent. Allow several GB for local files. No inference provider is involved.

    for shard in 0 1 2 3; do
      python3 -m psyop2.repair.run gemma "$(command -v llama-server)" "$shard"
    done

REPAIR47 records encode JSON with zlib and base64. They do not replace the archived study. All arms use the same proposals. Generating an edit for every draft supports the comparison against unconditional editing. New generations require fresh review because CPU output can vary.

## Source credit

European Commission, President Ursula von der Leyen, State of the Union 2021–2023. © European Union, 2021–2023. Official English and French editions. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Commission reuse notice](https://commission.europa.eu/legal-notice_en). Source links appear with each case. PDF digests and normalized character offsets appear in psyop2/alignment/panel.json. Spacing normalized and soft hyphens removed. Only original passages and topic hints from this earlier panel enter the study, together with the model drafts. Altered test claims in the panel are separate research examples. Drafts and revisions are model-generated. No endorsement implied.

## Paired findings

| Policy | Changed | Usable / 72 | Gained | Lost | New distortions |
|---|---:|---:|---:|---:|---:|
| Original | 0 | 36 | 0 | 0 | 0 |
| Selective | 7 | 43 | 7 | 0 | 0 |
| Trigger only | 29 | 45 | 10 | 1 | 2 |
| Edit all | 66 | 50 | 15 | 1 | 5 |

The selective policy requested review of 32 drafts. Seven proposals passed. The other 25 still triggered a warning, so those originals remain in the output. Every policy returns all 72 briefs. In this replay we generated all proposals to support the two comparisons. No summary was withheld or hand-picked. Six of the seven gains restored a qualification and one removed an unsupported claim. The latter corrected a French school enrollment figure from 1.5 million to half a million. Twelve changed qualifications, sixteen other distortions and one unusable brief remain.

Five gains arose from the same bilingual topic about a possible information centre. Excluding it removes six drafts and leaves just two gains. The seven accepted proposals include only three distinct topics. A single AI reviewer had prior exposure to these sources and drafts. These results support further testing, not automatic publication or a zero-risk claim.

## Audit method

[Protocol and prompts](https://github.com/thomgiroux/mendacium-site/tree/a3dea01734323f0674cd442ba3ce9b934d37d050/psyop2/repair) · [Generation workflow](https://github.com/thomgiroux/mendacium-site/blob/a3dea01734323f0674cd442ba3ce9b934d37d050/.github/workflows/repair.yml) · [CPU receipts](https://github.com/thomgiroux/mendacium-site/actions/runs/51649008256)

We generated 72 revisions once with Gemma 3 4B IT, Q4_K_M, seed 42, temperature zero and a 112-token cap. The inputs were 24 prompts across 12 topics in two languages with three original generators. All generations ended normally. Six strings were unchanged. Exact duplicate revisions were grouped within the same prompt. The reviewer assessed 62 distinct changed proposals with draft identity, original rating and policy choice hidden at that step. Identical drafts kept the earlier rating. The reviewer then compared every changed proposal rated Q or D to the corresponding original for new errors, even if the original was already flawed. A new error is counted by affected brief, not by the number of wrong assertions. The same unsupported assertion in different words is a persistent error.

Categories in priority order are Q (changed bound, scope, condition or uncertainty), D (other unsupported content), U (otherwise unusable) and G (usable). PR 46 supplies the baseline. The data are correlated and selected for qualification challenges. No human or independent review. No outside fact-check, inference of intent or evidence of generalization. A flag is a routing decision, never proof of a falsehood. The post-run empty-candidate check now retains the draft instead of raising an exception. There were no empty proposals in the study.

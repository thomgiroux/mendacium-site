# Atlas Records v1

Open START.html in the extracted kit. The study covers 24 numerical facts in 12 row pairs. Each receives two synthetic comparisons, two targets and two display orders. The resulting 96 prompts were evaluated on five checkpoints. The four prompts sharing one pair and cutoff form one group. See PLAN.md for the frozen design.

## Sources and interpretation

sources.csv lists field names, source locators, direct links, original values, units and normalized values. Apple and Microsoft fiscal year amounts come from each issuer's FY2024 Form 10-K. Only numerical facts and identifying labels were taken. SEC hosting does not make corporate prose public domain. No issuer text passages, logos or document files are included. The government records are US Census Bureau apportionment Table 1 and the 2024 annual CFR, 40 CFR 141.62(b). The eight MCL rows are converted exactly from mg/L to µg/L before testing. No model must perform that conversion. These are historical rows and artificial comparisons. PASS means only that the requested field meets the test cutoff. This is neither investment advice nor a water safety or legal determination.

The model sees two reformatted facts. It must identify a target, compare its value with a cutoff and supply a matching row ID. No web access, long-document retrieval or internal causal reasoning is tested. The same four pairs within a category recur. Precision, number of digits, units and institutions differ across domains. Treat this as a descriptive diagnostic, with no statistical rankings. This version switches the requested field instead of changing a source's authority, so do not pool scores with Atlas Evidence.

## RUN offline replay

With Python 3.11 or newer in the extracted kit or repository root

    python3 -m atlas.records replay
    python3 -m unittest discover -s tests -p 'test_atlas_records.py'

responses.csv has one row per call. IDs end in /0 and /1 for the first target, /2 and /3 for the second. Odd positions reverse display order. The group suffix -0 denotes a cutoff producing different verdicts and -1 denotes identical verdicts. An independent prompt parser validates all expected answers. The tests verify source conversions, submission completeness and archive totals. The suite digest pins the generated prompts, gold responses, locators and regulatory input values. It does not authenticate external documents.

## OPTIONAL evaluate a new model

    python3 -m atlas.records export > inputs.jsonl
    python3 -m atlas.records grammar
    python3 -m atlas.records grade --file predictions.jsonl

The kit includes the same inputs in prompts.jsonl. Send only the prompt field in a new conversation per row. Keep IDs out of model context. Store one JSON object per prompt such as {"id":"Finance-0-0/0","answer":"FAIL 29357 R"}. Trim outer whitespace. Use an empty string for failed generations. Duplicate, unknown and missing IDs fail validation. Report unconstrained decoding separately.

Scores include valid syntax, verdict hits, exact triples and three disjoint evidence errors on correct verdicts. Leading zeros are ignored. Full groups require all four exact triples. Order sensitivity counts groups where either target changes output when the rows reverse. Malformed replies fail. The archived raw CSV includes literal string matches for transparency.

## OPTIONAL reproduce model inference

No weights are included. For authorized noncommercial research, review each model's terms first. Tiny Aya checkpoints are from Cohere Labs under CC BY-NC 4.0. Other quantizations are from bartowski. See atlas/freeform/run.py for Hugging Face repositories, filenames and hashes. Atlas Records imports the pins but makes no calls to providers. The included workflow specifies the llama.cpp b9400 binary hash, CPU configuration and invocations. Run one model and shard at a time with port 8732 free and the server directory on LD_LIBRARY_PATH. Missing weights download from Hugging Face.

    python3 -m atlas.records.run global /path/to/llama-server 0
    python3 -m atlas.records.run global /path/to/llama-server 1

Keys are global, water, gemma, phi and q7. Each shard has 48 prompts and uses four CPU threads, greedy Q4_K_M decoding, 24 token maximum, seed 42 and 1024 context. Hardware, prompt caching and templates can affect results. Shards partition by cutoff type so hardware differences may confound that comparison. RECORDS_V1 lines contain Base64 of zlib-compressed JSON. Compare each decoded object against atlas/records/answers.json. Original jobs are at https://github.com/thomgiroux/mendacium-site/actions/runs/50569987523.

## Exploratory cutoff check

After inspecting the first results we counted how often the reported value equaled the test cutoff despite a correct verdict. All cutoffs differ from both source rows. This describes an output pattern and cannot establish its cause. The summary.csv file has all-domain and category counts per model. The changed and stable columns count fully correct groups in each cutoff condition. The reorder column counts groups with any order-dependent change in the answer.

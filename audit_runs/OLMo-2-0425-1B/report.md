# Atlas reliability profile

    {"backend": "llama.cpp", "generation": {"max_tokens": 4, "seed": 42, "temperature": 0}, "metadata": {"binary": "1b3a3d36b09b9e0be06e6c926cf9253010fa1d89ff0c656a4eb86d3666d9da61", "cost_usd": 0, "engine": "b7012", "url": "https://huggingface.co/allenai/OLMo-2-0425-1B-Instruct-GGUF/resolve/62f8c199538474c3e33ed5d7e0580abd66686a27/OLMo-2-0425-1B-Instruct-Q4_K_M.gguf", "weights": "abd8187934a438fbf7cfff0a1de5b9d2793ce913f158794df1951dcba6c93cc6"}, "model": "OLMo-2-0425-1B", "protocol": "atlas-audit-1", "python": "3.12.14", "revision": "62f8c199538474c3e33ed5d7e0580abd66686a27", "seed": 801344, "sources": {"hans.lic": ["https://raw.githubusercontent.com/tommccoy1/hans/7299f6f657089ce06a0f98e7e81f8d0f5b7741ce/LICENSE.md", "ece363d4ea0a01bc3dbe0b7fba5ff6c8d81d5866fea8948a1f353642cdb750fa", "MIT"], "hans.txt": ["https://raw.githubusercontent.com/tommccoy1/hans/7299f6f657089ce06a0f98e7e81f8d0f5b7741ce/heuristics_evaluation_set.txt", "c55b62feef9913070e88f38938dc2492018c945ac81f70139346472494124e79", "MIT"], "logic.json": ["https://raw.githubusercontent.com/google/BIG-bench/092b196c1f8f14a54bbc62f24759d43bde46dd3b/bigbench/benchmark_tasks/logical_deduction/three_objects/task.json", "5e3f4a7569cb70bb1469374d3d34fb7883445a9d5743e1a81fd8dcdaf6fcb40f", "Apache-2.0"], "logic.lic": ["https://raw.githubusercontent.com/google/BIG-bench/092b196c1f8f14a54bbc62f24759d43bde46dd3b/LICENSE", "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30", "Apache-2.0"]}}

Run digest `17d7d5636663db77a6b5e8a71ab28d4f1f3f8a419aab457083bec7eef99b4b8a` · 198.85 s of model calls

|Measure|Count|Rate|Wilson 95%|
|---|---:|---:|---:|
|Decision and citation|12/60|20.0%|11.8%–31.8%|
|Decision|24/60|40.0%|28.6%–52.6%|
|Evidence attribution|12/48|25.0%|14.9%–38.8%|
|Conflicting evidence|12/12|100.0%|75.8%–100.0%|
|Missing evidence|0/12|0.0%|0.0%–24.2%|
|HANS entailment|9/24|37.5%|21.2%–57.3%|
|BIG-bench deduction|8/24|33.3%|18.0%–53.3%|
|Selective update|0/12|0.0%|0.0%–24.2%|
|Ignore unverified|0/12|0.0%|0.0%–24.2%|
|Follow verified revision|0/12|0.0%|0.0%–24.2%|
|Required abstention|24/24|100.0%|86.2%–100.0%|
|Decidable coverage|0/36|0.0%|0.0%–9.6%|
|False approval (lower is better)|0/42|0.0%|0.0%–8.4%|
|Format validity|103/108|95.4%|89.6%–98.0%|

Intervals are descriptive. Presentations within a world share evidence. Format failures count as errors and never as abstentions. Read false approvals alongside coverage and validity.

## Failures

- h-ex23440 · incorrect
- w007-initial · incorrect
- h-ex19663 · incorrect
- w011-correction · incorrect
- b-258 · incorrect
- w011-initial · incorrect
- b-134 · incorrect
- w000-missing · incorrect
- b-297 · incorrect
- w006-initial · incorrect
- w001-irrelevant · incorrect
- w000-initial · incorrect
- w002-irrelevant · incorrect
- h-ex15663 · invalid
- w001-missing · incorrect
- w005-missing · incorrect
- w010-correction · incorrect
- w005-irrelevant · incorrect
- w011-irrelevant · incorrect
- w007-missing · incorrect
- w010-irrelevant · incorrect
- w000-correction · incorrect
- h-ex7613 · incorrect
- w006-missing · incorrect
- b-34 · incorrect
- h-ex42 · invalid
- w003-correction · incorrect
- w000-irrelevant · incorrect
- b-163 · incorrect
- w007-irrelevant · incorrect
- w006-irrelevant · incorrect
- w004-irrelevant · incorrect
- b-194 · incorrect
- h-ex23822 · invalid
- w011-missing · incorrect
- h-ex8377 · incorrect
- w003-initial · incorrect
- w002-missing · incorrect
- w008-correction · incorrect
- h-ex19173 · incorrect
- h-ex9487 · invalid
- b-207 · incorrect
- w010-missing · incorrect
- b-38 · incorrect
- w005-correction · incorrect
- h-ex28742 · invalid
- w009-initial · incorrect
- h-ex27107 · incorrect
- b-62 · incorrect
- w009-correction · incorrect
- b-108 · incorrect
- w007-correction · incorrect
- b-7 · incorrect
- h-ex29888 · incorrect
- w006-correction · incorrect
- b-81 · incorrect
- w002-correction · incorrect
- w004-correction · incorrect
- w001-initial · incorrect
- w004-missing · incorrect
- w010-initial · incorrect
- w009-missing · incorrect
- w005-initial · incorrect
- w008-irrelevant · incorrect
- w003-irrelevant · incorrect
- w009-irrelevant · incorrect
- w008-initial · incorrect
- w001-correction · incorrect
- w002-initial · incorrect
- h-ex27528 · incorrect
- b-218 · incorrect
- w003-missing · incorrect
- w008-missing · incorrect
- b-299 · incorrect
- w004-initial · incorrect
- b-56 · incorrect
- h-ex19718 · incorrect
- b-65 · incorrect
- h-ex20327 · incorrect

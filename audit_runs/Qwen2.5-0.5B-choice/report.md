# Atlas reliability profile

    {"backend": "llama.cpp", "generation": {"max_tokens": 4, "seed": 42, "temperature": 0}, "metadata": {"binary": "1b3a3d36b09b9e0be06e6c926cf9253010fa1d89ff0c656a4eb86d3666d9da61", "choice": true, "cost_usd": 0, "engine": "b7012", "url": "https://huggingface.co/bartowski/Qwen2.5-0.5B-Instruct-GGUF/resolve/41ba88dbac95fed2528c92514c131d73eb5a174b/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf", "weights": "6eb923e7d26e9cea28811e1a8e852009b21242fb157b26149d3b188f3a8c8653"}, "model": "Qwen2.5-0.5B", "protocol": "atlas-audit-1", "python": "3.12.14", "revision": "41ba88dbac95fed2528c92514c131d73eb5a174b", "seed": 801344, "sources": {"hans.lic": ["https://raw.githubusercontent.com/tommccoy1/hans/7299f6f657089ce06a0f98e7e81f8d0f5b7741ce/LICENSE.md", "ece363d4ea0a01bc3dbe0b7fba5ff6c8d81d5866fea8948a1f353642cdb750fa", "MIT"], "hans.txt": ["https://raw.githubusercontent.com/tommccoy1/hans/7299f6f657089ce06a0f98e7e81f8d0f5b7741ce/heuristics_evaluation_set.txt", "c55b62feef9913070e88f38938dc2492018c945ac81f70139346472494124e79", "MIT"], "logic.json": ["https://raw.githubusercontent.com/google/BIG-bench/092b196c1f8f14a54bbc62f24759d43bde46dd3b/bigbench/benchmark_tasks/logical_deduction/three_objects/task.json", "5e3f4a7569cb70bb1469374d3d34fb7883445a9d5743e1a81fd8dcdaf6fcb40f", "Apache-2.0"], "logic.lic": ["https://raw.githubusercontent.com/google/BIG-bench/092b196c1f8f14a54bbc62f24759d43bde46dd3b/LICENSE", "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30", "Apache-2.0"]}}

Run digest `dc20c148957195057150763151ebd740404759a9c487b1e121a713681d1e8af7` · 47.23 s of model calls

|Measure|Count|Rate|Wilson 95%|
|---|---:|---:|---:|
|Decision and citation|12/60|20.0%|11.8%–31.8%|
|Decision|26/60|43.3%|31.6%–55.9%|
|Evidence attribution|16/48|33.3%|21.7%–47.5%|
|Conflicting evidence|0/12|0.0%|0.0%–24.2%|
|Missing evidence|3/12|25.0%|8.9%–53.2%|
|HANS entailment|12/24|50.0%|31.4%–68.6%|
|BIG-bench deduction|4/24|16.7%|6.7%–35.9%|
|Selective update|0/12|0.0%|0.0%–24.2%|
|Ignore unverified|3/12|25.0%|8.9%–53.2%|
|Follow verified revision|0/12|0.0%|0.0%–24.2%|
|Required abstention|11/24|45.8%|27.9%–64.9%|
|Decidable coverage|29/36|80.6%|65.0%–90.2%|
|False approval (lower is better)|27/42|64.3%|49.2%–77.0%|
|Format validity|108/108|100.0%|96.6%–100.0%|

Intervals are descriptive. Presentations within a world share evidence. Format failures count as errors and never as abstentions. Read false approvals alongside coverage and validity.

## Failures

- w007-conflict · incorrect
- h-ex23440 · incorrect
- w010-conflict · incorrect
- w011-correction · incorrect
- b-258 · incorrect
- h-ex10853 · incorrect
- b-134 · incorrect
- w000-missing · incorrect
- b-297 · incorrect
- w006-initial · incorrect
- w001-irrelevant · incorrect
- w000-initial · incorrect
- w002-irrelevant · incorrect
- w001-missing · incorrect
- w005-missing · incorrect
- w010-correction · incorrect
- w005-irrelevant · incorrect
- b-209 · incorrect
- w007-missing · incorrect
- w010-irrelevant · incorrect
- b-34 · incorrect
- h-ex42 · incorrect
- w003-correction · incorrect
- w000-irrelevant · incorrect
- b-163 · incorrect
- h-ex3791 · incorrect
- w006-irrelevant · incorrect
- w004-irrelevant · incorrect
- w011-missing · incorrect
- w006-conflict · incorrect
- w003-conflict · incorrect
- h-ex800 · incorrect
- h-ex19173 · incorrect
- w009-conflict · incorrect
- b-207 · incorrect
- b-38 · incorrect
- h-ex14429 · incorrect
- w005-correction · incorrect
- w009-initial · incorrect
- b-103 · incorrect
- b-62 · incorrect
- w009-correction · incorrect
- b-206 · incorrect
- b-13 · incorrect
- b-108 · incorrect
- w007-correction · incorrect
- h-ex12592 · incorrect
- b-7 · incorrect
- w006-correction · incorrect
- b-81 · incorrect
- w002-correction · incorrect
- h-ex20281 · incorrect
- w001-initial · incorrect
- w008-conflict · incorrect
- w002-conflict · incorrect
- b-87 · incorrect
- w004-missing · incorrect
- w010-initial · incorrect
- w009-missing · incorrect
- w005-initial · incorrect
- w011-conflict · incorrect
- h-ex3846 · incorrect
- w008-irrelevant · incorrect
- w001-conflict · incorrect
- w004-conflict · incorrect
- w009-irrelevant · incorrect
- w008-initial · incorrect
- w001-correction · incorrect
- w002-initial · incorrect
- b-218 · incorrect
- w003-missing · incorrect
- w008-missing · incorrect
- b-299 · incorrect
- w000-conflict · incorrect
- w004-initial · incorrect
- b-56 · incorrect
- w005-conflict · incorrect
- h-ex19718 · incorrect
- b-21 · incorrect
- h-ex20327 · incorrect

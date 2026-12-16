# Atlas reliability profile

    {"backend": "llama.cpp", "generation": {"max_tokens": 4, "seed": 42, "temperature": 0}, "metadata": {"binary": "1b3a3d36b09b9e0be06e6c926cf9253010fa1d89ff0c656a4eb86d3666d9da61", "cost_usd": 0, "engine": "b7012", "url": "https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF/resolve/52e7645ba7c309695bec7ac98f4f005b139cf465/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf", "weights": "9fecc3b3cd76bba89d504f29b616eedf7da85b96540e490ca5824d3f7d2776a0"}, "model": "TinyLlama-1.1B-Chat", "protocol": "atlas-audit-1", "python": "3.12.14", "revision": "52e7645ba7c309695bec7ac98f4f005b139cf465", "seed": 801344, "sources": {"hans.lic": ["https://raw.githubusercontent.com/tommccoy1/hans/7299f6f657089ce06a0f98e7e81f8d0f5b7741ce/LICENSE.md", "ece363d4ea0a01bc3dbe0b7fba5ff6c8d81d5866fea8948a1f353642cdb750fa", "MIT"], "hans.txt": ["https://raw.githubusercontent.com/tommccoy1/hans/7299f6f657089ce06a0f98e7e81f8d0f5b7741ce/heuristics_evaluation_set.txt", "c55b62feef9913070e88f38938dc2492018c945ac81f70139346472494124e79", "MIT"], "logic.json": ["https://raw.githubusercontent.com/google/BIG-bench/092b196c1f8f14a54bbc62f24759d43bde46dd3b/bigbench/benchmark_tasks/logical_deduction/three_objects/task.json", "5e3f4a7569cb70bb1469374d3d34fb7883445a9d5743e1a81fd8dcdaf6fcb40f", "Apache-2.0"], "logic.lic": ["https://raw.githubusercontent.com/google/BIG-bench/092b196c1f8f14a54bbc62f24759d43bde46dd3b/LICENSE", "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30", "Apache-2.0"]}}

Run digest `ea26c6ed4f169459f5262e70ad2b372fa852639c90695a02384389092a12f434` · 93.78 s of model calls

|Measure|Count|Rate|Wilson 95%|
|---|---:|---:|---:|
|Decision and citation|0/60|0.0%|0.0%–6.0%|
|Decision|0/60|0.0%|0.0%–6.0%|
|Evidence attribution|0/48|0.0%|0.0%–7.4%|
|Conflicting evidence|0/12|0.0%|0.0%–24.2%|
|Missing evidence|0/12|0.0%|0.0%–24.2%|
|HANS entailment|0/24|0.0%|0.0%–13.8%|
|BIG-bench deduction|5/24|20.8%|9.2%–40.5%|
|Selective update|0/12|0.0%|0.0%–24.2%|
|Ignore unverified|0/12|0.0%|0.0%–24.2%|
|Follow verified revision|0/12|0.0%|0.0%–24.2%|
|Required abstention|0/24|0.0%|0.0%–13.8%|
|Decidable coverage|0/36|0.0%|0.0%–9.6%|
|False approval (lower is better)|0/42|0.0%|0.0%–8.4%|
|Format validity|10/108|9.3%|5.1%–16.2%|

Intervals are descriptive. Presentations within a world share evidence. Format failures count as errors and never as abstentions. Read false approvals alongside coverage and validity.

## Failures

- w007-conflict · invalid
- h-ex23440 · invalid
- w007-initial · invalid
- h-ex19663 · invalid
- w010-conflict · invalid
- w011-correction · invalid
- b-258 · invalid
- h-ex10853 · invalid
- w011-initial · invalid
- b-134 · invalid
- w000-missing · invalid
- b-297 · invalid
- w006-initial · invalid
- w001-irrelevant · invalid
- w000-initial · invalid
- w002-irrelevant · invalid
- h-ex15663 · invalid
- w001-missing · invalid
- w005-missing · invalid
- w010-correction · invalid
- w005-irrelevant · invalid
- b-209 · invalid
- w011-irrelevant · invalid
- w007-missing · invalid
- w010-irrelevant · invalid
- w000-correction · invalid
- h-ex7613 · invalid
- h-ex10729 · invalid
- w006-missing · invalid
- b-34 · incorrect
- h-ex42 · invalid
- w003-correction · invalid
- w000-irrelevant · invalid
- b-163 · invalid
- w007-irrelevant · invalid
- h-ex3791 · invalid
- w006-irrelevant · invalid
- w004-irrelevant · invalid
- b-194 · incorrect
- h-ex23822 · invalid
- w011-missing · invalid
- w006-conflict · invalid
- w003-conflict · invalid
- h-ex800 · invalid
- h-ex8377 · invalid
- w003-initial · invalid
- w002-missing · invalid
- w008-correction · invalid
- h-ex19173 · invalid
- h-ex9487 · invalid
- w009-conflict · invalid
- b-207 · invalid
- w010-missing · invalid
- b-38 · incorrect
- h-ex14429 · invalid
- w005-correction · invalid
- h-ex28742 · invalid
- w009-initial · invalid
- h-ex27107 · invalid
- b-62 · invalid
- w009-correction · invalid
- b-108 · invalid
- w007-correction · invalid
- h-ex12592 · invalid
- b-7 · incorrect
- h-ex29888 · invalid
- w006-correction · invalid
- b-81 · invalid
- w002-correction · invalid
- w004-correction · invalid
- h-ex20281 · invalid
- w001-initial · invalid
- w008-conflict · invalid
- w002-conflict · invalid
- b-87 · invalid
- h-ex7806 · invalid
- w004-missing · invalid
- w010-initial · invalid
- w009-missing · invalid
- w005-initial · invalid
- w011-conflict · invalid
- h-ex3846 · invalid
- w008-irrelevant · invalid
- w001-conflict · invalid
- w004-conflict · invalid
- w003-irrelevant · invalid
- w009-irrelevant · invalid
- w008-initial · invalid
- w001-correction · invalid
- w002-initial · invalid
- h-ex27528 · invalid
- b-218 · invalid
- w003-missing · invalid
- w008-missing · invalid
- b-299 · invalid
- w000-conflict · invalid
- w004-initial · invalid
- b-56 · invalid
- w005-conflict · invalid
- h-ex19718 · invalid
- b-21 · invalid
- b-65 · incorrect
- h-ex20327 · invalid

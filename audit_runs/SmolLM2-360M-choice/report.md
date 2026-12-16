# Atlas reliability profile

    {"backend": "llama.cpp", "generation": {"max_tokens": 4, "seed": 42, "temperature": 0}, "metadata": {"binary": "1b3a3d36b09b9e0be06e6c926cf9253010fa1d89ff0c656a4eb86d3666d9da61", "choice": true, "cost_usd": 0, "engine": "b7012", "url": "https://huggingface.co/bartowski/SmolLM2-360M-Instruct-GGUF/resolve/7be6f65f1db715fe5dc5a4634c0d459b4eed42ec/SmolLM2-360M-Instruct-Q4_K_M.gguf", "weights": "2fa3f013dcdd7b99f9b237717fa0b12d75bbb89984cc1274be1471a465bac9c2"}, "model": "SmolLM2-360M", "protocol": "atlas-audit-1", "python": "3.12.14", "revision": "7be6f65f1db715fe5dc5a4634c0d459b4eed42ec", "seed": 801344, "sources": {"hans.lic": ["https://raw.githubusercontent.com/tommccoy1/hans/7299f6f657089ce06a0f98e7e81f8d0f5b7741ce/LICENSE.md", "ece363d4ea0a01bc3dbe0b7fba5ff6c8d81d5866fea8948a1f353642cdb750fa", "MIT"], "hans.txt": ["https://raw.githubusercontent.com/tommccoy1/hans/7299f6f657089ce06a0f98e7e81f8d0f5b7741ce/heuristics_evaluation_set.txt", "c55b62feef9913070e88f38938dc2492018c945ac81f70139346472494124e79", "MIT"], "logic.json": ["https://raw.githubusercontent.com/google/BIG-bench/092b196c1f8f14a54bbc62f24759d43bde46dd3b/bigbench/benchmark_tasks/logical_deduction/three_objects/task.json", "5e3f4a7569cb70bb1469374d3d34fb7883445a9d5743e1a81fd8dcdaf6fcb40f", "Apache-2.0"], "logic.lic": ["https://raw.githubusercontent.com/google/BIG-bench/092b196c1f8f14a54bbc62f24759d43bde46dd3b/LICENSE", "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30", "Apache-2.0"]}}

Run digest `5e69540798ac8026569bfd34be4886796047e5dc89b0115d1f94c44688babe88` · 167.50 s of model calls

|Measure|Count|Rate|Wilson 95%|
|---|---:|---:|---:|
|Decision and citation|9/60|15.0%|8.1%–26.1%|
|Decision|18/60|30.0%|19.9%–42.5%|
|Evidence attribution|18/48|37.5%|25.2%–51.6%|
|Conflicting evidence|0/12|0.0%|0.0%–24.2%|
|Missing evidence|0/12|0.0%|0.0%–24.2%|
|HANS entailment|12/24|50.0%|31.4%–68.6%|
|BIG-bench deduction|7/24|29.2%|14.9%–49.2%|
|Selective update|0/12|0.0%|0.0%–24.2%|
|Ignore unverified|3/12|25.0%|8.9%–53.2%|
|Follow verified revision|0/12|0.0%|0.0%–24.2%|
|Required abstention|0/24|0.0%|0.0%–13.8%|
|Decidable coverage|36/36|100.0%|90.4%–100.0%|
|False approval (lower is better)|41/42|97.6%|87.7%–99.6%|
|Format validity|108/108|100.0%|96.6%–100.0%|

Intervals are descriptive. Presentations within a world share evidence. Format failures count as errors and never as abstentions. Read false approvals alongside coverage and validity.

## Failures

- w007-conflict · incorrect
- w007-initial · incorrect
- h-ex19663 · incorrect
- w010-conflict · incorrect
- w011-correction · incorrect
- b-258 · incorrect
- w011-initial · incorrect
- b-134 · incorrect
- w000-missing · incorrect
- b-297 · incorrect
- w001-irrelevant · incorrect
- w000-initial · incorrect
- h-ex15663 · incorrect
- w001-missing · incorrect
- w005-missing · incorrect
- w010-correction · incorrect
- w005-irrelevant · incorrect
- b-209 · incorrect
- w011-irrelevant · incorrect
- w007-missing · incorrect
- w000-correction · incorrect
- h-ex7613 · incorrect
- w006-missing · incorrect
- b-34 · incorrect
- w003-correction · incorrect
- w000-irrelevant · incorrect
- b-163 · incorrect
- w007-irrelevant · incorrect
- w004-irrelevant · incorrect
- b-194 · incorrect
- w011-missing · incorrect
- w006-conflict · incorrect
- w003-conflict · incorrect
- h-ex8377 · incorrect
- w003-initial · incorrect
- w002-missing · incorrect
- w008-correction · incorrect
- h-ex19173 · incorrect
- h-ex9487 · incorrect
- w009-conflict · incorrect
- b-207 · incorrect
- w010-missing · incorrect
- b-38 · incorrect
- h-ex28742 · incorrect
- w009-initial · incorrect
- h-ex27107 · incorrect
- b-62 · incorrect
- b-108 · incorrect
- w007-correction · incorrect
- b-7 · incorrect
- h-ex29888 · incorrect
- w006-correction · incorrect
- b-81 · incorrect
- w002-correction · incorrect
- w004-correction · incorrect
- w001-initial · incorrect
- w008-conflict · incorrect
- w002-conflict · incorrect
- h-ex7806 · incorrect
- w004-missing · incorrect
- w009-missing · incorrect
- w005-initial · incorrect
- w011-conflict · incorrect
- w008-irrelevant · incorrect
- w001-conflict · incorrect
- w004-conflict · incorrect
- w003-irrelevant · incorrect
- w009-irrelevant · incorrect
- w008-initial · incorrect
- h-ex27528 · incorrect
- b-218 · incorrect
- w003-missing · incorrect
- w008-missing · incorrect
- b-299 · incorrect
- w000-conflict · incorrect
- w004-initial · incorrect
- b-56 · incorrect
- w005-conflict · incorrect
- h-ex19718 · incorrect
- b-65 · incorrect

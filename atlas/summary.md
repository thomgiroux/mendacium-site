# Atlas v0.1 synthetic run

First proposal **rejected**. Scope follow-up **rejected**. Consistency **rejected**. Human review required.

|Study and family|Exact baseline → proposal|Decision accuracy|Coverage|False approvals|Gate|
|---|---|---|---|---|---|
|first / threshold|29.9% → 30.2%|70.1% → 70.5%|51.7% → 52.1%|0 → 0 of 150|pass|
|first / fallback|48.9% → 76.7%|80.0% → 92.2%|67.8% → 63.3%|9 → 0 of 87|coverage_loss|
|first / mandatory|50.0% → 76.1%|79.4% → 93.3%|71.7% → 71.1%|9 → 0 of 116|pass|
|scope / threshold|29.9% → 77.8%|70.1% → 92.4%|51.7% → 74.7%|0 → 1 of 150|false_approval_increase, unsupported_increase|
|scope / exactly_one|24.2% → 55.8%|60.8% → 76.7%|20.0% → 37.5%|0 → 0 of 103|pass|
|scope / unanimity|27.5% → 60.0%|58.3% → 79.2%|29.2% → 50.0%|0 → 0 of 105|unsupported_increase|
|consistency / exception|19.2% → 56.7%|49.2% → 89.2%|30.0% → 66.7%|2 → 0 of 96|pass|
|consistency / override|14.2% → 48.3%|42.5% → 69.2%|20.8% → 48.3%|0 → 2 of 60|false_approval_increase|
|consistency / threshold|29.9% → 80.9%|70.1% → 93.1%|51.7% → 74.7%|0 → 0 of 150|pass|

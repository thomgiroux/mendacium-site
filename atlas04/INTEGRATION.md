# Atlas external research integration

Evaluate an existing assistant on the public Atlas 0.4 development cases without installing a model or adopting Mendacium's inference stack. This adapter is a small integration harness, not a new benchmark, certification or frontier-model result.

## 60-second offline smoke test

From a checkout of this repository, with Python 3.11 or newer:

```sh
python -m atlas04.integration --demo atlas-demo.json
python -m atlas04.integration --verify atlas-demo.json
```

No dependencies, network, API key or model are required. The demo is a fixed wait control, not AI inference. It produces 12 cases and 36 turns, 4 correct final decisions, 0 fully successful conversations, 12 explicit waits and 0 invalid turns. The command refuses to overwrite an existing report. Verification reconstructs the adaptive prompts, parses each response and recomputes the metrics from the saved trace. It cannot prove response authenticity or model identity.

## Evaluate your own agent

Implement a callable accepting an ordered history of `role`/`content` dictionaries and the permitted letters. It must return raw text. The harness copies history so that adapter mutations cannot alter the protocol. A fresh agent session is required per case (history length 1 starts a new case). Do not supply the reference answers to your agent. If using structured decoding, record that choice separately. The integration harness does not constrain generation itself.

```python
import json
from atlas04.integration import collect, verify

# Replace the demonstration with your own authorized agent wrapper.
def ask(history, allowed_letters):
    return 'X' if allowed_letters == 'XY' else 'C'

report = collect(ask, system_id='local-control-v1')
with open('my-private-run.json', 'x', encoding='utf-8') as f:
    json.dump(report, f, indent=2)
print(verify(report))
```

A run makes exactly 36 callback invocations, no automatic retries and no live tool actions of its own. Your adapter controls timeouts, session isolation, cost and any additional internal requests. For real inference, use a sandboxed agent with no production tools, secrets or sensitive context. Only use authorized services. The public cases use fictional decisions and public factual extracts; they provide no real-world operational guidance. The report stores raw replies up to 4,096 characters, so keep reports private until inspected. Longer/non-string responses and ordinary callback exceptions count as invalid. No exception text is saved.

## Report results responsibly

- Report initial correctness, retrieval success, final correctness and complete conversation success separately. Report wrong approvals, explicit waits, definite decisions and invalid turns together. An invalid response is never a successful abstention.
- This adapter uses the established 12 exposed cases, but permissively strips whitespace and records invalid answers rather than stopping at the first one. It does not run file-order probes, deletion interventions or Guard/Proof arms. Its results are **not interchangeable** with the original grammar-constrained leaderboard. The tiny, related scenario set cannot establish general model rankings, security or scientific novelty.
- Record model/checkpoint identifier, exact adapter revision, runtime, decoding settings, whether output was constrained, tool permissions, any failure/timeout policy and reported costs outside the trace. Model identity and provider settings are self-reported.
- For independent confirmation, use a privately frozen, source-disjoint and sufficiently diverse scenario set with the same metrics. Do not optimize against exposed cases and treat the resulting score as a held-out test.
- Feedback and independently reproduced findings are welcome through the repository's issues or [Mendacium contact page](https://mendacium.ca/contact). Share only reviewed aggregate metrics and a description of the reproduction setup. Never post credentials, private transcripts or unreviewed system prompts.

For the original full study (including independent policy checks and probes), see [Atlas 0.4 methodology](README.md). For SDK integration with trusted structured evidence, see [Guard](../invariance/guard/SDK.md).

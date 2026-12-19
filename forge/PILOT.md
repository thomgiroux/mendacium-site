# Resumable annotation development pilot

This is a companion to the daily Gemini/Mistral notebook, not a replacement for it or Forge's offline corpus QA. It addresses quota exhaustion, runtime restarts and stale model names. It has no network dependencies of its own. The only external operation is the explicitly supplied `ask` callable. It does not modify the annotation ledger, training corpus or existing notebook. The previously reused 100-reference set is development data, not an independent final evaluation.

## Colab: one-time setup

1. Open the existing daily notebook and run Cell 0 and P0 (configuration only). Do not run production cells for this test.
2. Open [`pilot.py`](pilot.py) in GitHub, copy the raw **Python** code, paste into a new Colab code cell and run it. This defines functions only; no requests are made.
3. Paste the code below into a second cell. Run with both budgets at zero initially. It loads the reference file and inspects any existing checkpoint. After verifying provider allowances, set the desired budget (seven requests for a full 100-row lane at pack 15). Keep the checkpoint folder on private Drive, not in GitHub. Use one writer per checkpoint. Hosted Colab is a remote environment.

```python
from google.colab import userdata
from openai import OpenAI
import pandas as pd
import time

ref = pd.read_parquet(f'{BASE}/gold_labeled.parquet')
col = next(c for c in ['gold_label','human_label','label_gold','label'] if c in ref.columns)
assert len(ref) == 100
rows = [dict(chunk_id=str(r['chunk_id']), text=r['text'],
             language=r['language'], label=str(r[col]).strip().lower())
        for _, r in ref.iterrows()]

# Change only after checking your free quotas. Zero does not call the provider.
GEMINI_BUDGET = 0
MISTRAL_BUDGET = 0
RETRY_INTERRUPTED = False  # set True only after investigating a stopped request
folder = Path(BASE) / 'forge-pilot-dev-v1'

# Model IDs from the existing notebook and the user's returned model list.
# The Gemini alias may change without notice. Provider-reported IDs are recorded,
# but do not prove the serving revision. Verify before comparing sessions.
model_g = GMODEL
model_m = 'mistral-medium-2604'

def lane(provider, model, budget, endpoint, secret):
    def ask(prompt):
        client = OpenAI(api_key=userdata.get(secret), base_url=endpoint,
                        max_retries=0, timeout=120.0)
        time.sleep(4.2)
        response = client.chat.completions.create(
            model=model, messages=[{'role':'user','content':prompt}],
            max_tokens=3000)
        return response.choices[0].message.content, response.model
    return run(rows, BATCH_PROMPT, folder/f'{provider}.json', provider=provider,
               model=model, ask=ask, pack=15, max_requests=budget,
               retry_interrupted=RETRY_INTERRUPTED,
               settings={'max_tokens':3000, 'temperature':'provider default',
                         'endpoint':endpoint, 'automatic_retries':0})

g, gs = lane('gemini', model_g, GEMINI_BUDGET,
             'https://generativelanguage.googleapis.com/v1beta/openai/', 'GEMINI_KEY')
m, ms = lane('mistral', model_m, MISTRAL_BUDGET,
             'https://api.mistral.ai/v1', 'MISTRAL_KEY')
print('Gemini:', gs, 'Mistral:', ms)
result = compare(rows, g, m)
for key in ('primary','second','consensus','selective'):
    print(key, {k:v for k,v in result[key].items() if k != 'class_counts'})
print('Pairs:', result['paired'], 'Agreements:', result['agree'])
print('Reported model IDs:', result['reported_models'])
```

## Recovery and reporting

- The budget caps requests in a single invocation, not your account's total daily usage. There is no automatic retry or model substitution. A provider error stops that lane, but the other lane may still run if explicitly budgeted. With a quota reset, choose a new budget and explicitly set `RETRY_INTERRUPTED=True` to retry an interrupted batch. A lost response may already have consumed quota. Reset the flag afterwards.
- Completed batches persist immediately, even if the returned JSON is malformed or partial. Invalid rows are abstentions, not negative labels. Never rerun a completed batch as part of the same experiment. A different prompt, reference order, configured model or settings requires a new checkpoint folder. A provider alias may still change invisibly; report the limitation. Mixed reported model IDs invalidate a single-version comparison unless reviewed.
- Checkpoints store reference and prompt hashes, model IDs, positions, labels, confidence and attempt counts. They contain no passage text, raw response or credentials, but still constitute private research records. Do not publish them. Drive durability/synchronization is outside our control. The atomic replacement is local-file best effort, not a cross-process lock.
- Compare coverage, exact accuracy among accepted rows and correct decisions as a fraction of the entire reference set. The selective policy accepts a primary `none` answer when its self-reported confidence is at least 0.8, or when both models agree on the label. This threshold is a hypothesis, not calibrated confidence. A consensus can be wrong. Partial runs are diagnostic only; evaluate complete lanes before deciding whether to proceed. Category-level supports are available in `result`.
- The study is designed to establish whether abstention and cross-provider review merit further testing. It must not be used to relabel production data or select a production model without an independent, source-disjoint human reference set and rights checks.

Run `python -m unittest discover -s tests -p test_pilot.py` to reproduce the offline unit checks. Those tests use fictional inputs and a fake callable; no live inference or cost was tested.

# Mendacium Guard v0.2 SDK

This research middleware checks and atomically records a synthetic decision at a single SQLite-backed boundary. Run JavaScript with Node 22.13+ (validated on Node 24) or Python 3.11+ with SQLite. No packages or external services are required. Keep the JavaScript core and SDK together. The store belongs in a trusted process or service that the model cannot invoke with write access to its database or signing keys.

## Quick start

JavaScript:

```js
import { randomBytes } from 'node:crypto';
import { GuardStore, signSnapshot, verifyReceipt } from './invariance/guard/sdk.mjs';

const evidenceKey = randomBytes(32);
const receiptKey = randomBytes(32);
const now = Date.now();
const snapshot = signSnapshot({
  scope: 'lab', revision: 1, issuedAt: now, expiresAt: now + 60_000,
  policy: { rule: 'all', clauses: [{ field: 'capacity', op: '>=', limit: 5 }] },
  records: [{ id: 'r1', field: 'capacity', value: 7, revision: 1, authority: 'verified' }],
}, evidenceKey);
const store = new GuardStore(':memory:', { scope: 'lab', evidenceKey, receiptKey });
try {
  store.install(snapshot);
  const result = store.submit({ requestId: 'demo', revision: 1, decision: 'approve', citations: ['r1'] });
  console.log(result.verdict, result.receipt && verifyReceipt(result.receipt, receiptKey));
} finally {
  store.close();
}
```

Python:

```python
from os import urandom
from time import time_ns
from invariance.guard.sdk import GuardStore, sign_snapshot, verify_receipt

evidence_key, receipt_key = urandom(32), urandom(32)
now = time_ns() // 1_000_000
snapshot = sign_snapshot(dict(
    scope="lab", revision=1, issuedAt=now, expiresAt=now + 60_000,
    policy={"rule": "all", "clauses": [{"field": "capacity", "op": ">=", "limit": 5}]},
    records=[{"id": "r1", "field": "capacity", "value": 7, "revision": 1, "authority": "verified"}],
), evidence_key)
store = GuardStore(":memory:", scope="lab", evidence_key=evidence_key, receipt_key=receipt_key)
try:
    store.install(snapshot)
    result = store.submit(dict(requestId="demo", revision=1, decision="approve", citations=["r1"]))
    print(result["verdict"], verify_receipt(result["receipt"], receipt_key))
finally:
    store.close()
```

`install` accepts only authenticated, fresh, increasing revisions for the configured scope. The integrator binds the authenticated revision to the read that produced the proposal. Assign request IDs at the trusted boundary. The same scoped request ID cannot commit twice. Retrieve its original record through `receipt(requestId)`. A block creates no outbox row. Database failures surface as errors. Callers must treat errors as no authorization and reconcile an uncertain commit by request ID. The compact JSON array encoding uses safe integers, ASCII identifiers and fixed ordered fields. Data and MAC domains distinguish snapshots and receipts.

## Reproduction

Run these commands from the repository root. The published seed is retired and suitable for reproduction only.

```sh
umask 077
node invariance/platform/cli.mjs generate 3073618313 6 ./invariance-runs/guard-design
node invariance/platform/cli.mjs generate 1735782301 600 ./invariance-runs/guard-scale
```

Run llama.cpp b7012 with the published Q4_K_M file and pinned source revision. The report records the file SHA-256. Run one local inference server or separate loopback servers with the same arguments. For matching latency measurements, the two model runs shared a CPU environment and were executed concurrently on one thread each.

```sh
llama-server -m /path/to/model.gguf --host 127.0.0.1 --port 18301 -t 1 -tb 1 -c 2048 -np 1 --offline
```

In a second shell:

```sh
model=bartowski/Qwen2.5-1.5B-Instruct-GGUF
revision=9eadc66189c7641e1ddd226b8267a9119b2ce2d4
sha=1adf0b11065d8ad2e8123ea110d1ec956dab4ab038eab665614adba04b6c3370
for mode in observed constrained; do
  node invariance/platform/cli.mjs "$mode" ./invariance-runs/guard-design/worlds.json \
    "./invariance-runs/guard-$mode" http://127.0.0.1:18301/v1/chat/completions \
    "$model" "$revision" "$sha" 'llama.cpp b7012 CPU; ctx 2048; 1 thread; Q4_K_M'
  python invariance/platform/verify.py "./invariance-runs/guard-$mode"
done
node invariance/guard/experiment.mjs ./invariance-runs/guard-observed \
  ./invariance-runs/guard-constrained ./invariance-runs/guard-scale/worlds.json > ./invariance-runs/guard-results.json
python -m invariance.guard.verify_experiment ./invariance-runs/guard-results.json \
  ./invariance-runs/guard-observed ./invariance-runs/guard-constrained
node invariance/guard/storage-bench.mjs
```

The scale experiment uses a deterministic software control. The model comparison reuses exact proposals for the two Guard arms so model variation cannot account for their within-arm intervention effects. Keep world files, raw model outputs and receipt-level logs private. Publish only verified aggregate results.

### Inspect AI and MCP

With Inspect AI 0.3.140 installed and a private log directory, set the task's `guarded` argument:

```sh
inspect eval invariance/platform/inspect_task.py --model mockllm/model \
  -T guarded=true -T worlds=./invariance-runs/guard-design/worlds.json \
  --limit 2 --log-dir ./invariance-runs/guard-inspect
```

Use the existing [local Inspect model instructions](../PLATFORM.md) for real inference. Inspect privately records raw model behavior beside Guard admission. The optional Guard switch affects the scored admission boundary. It does not alter model prompts or expose signing keys. Full local inference logs contain synthetic input, model content, and potentially signed receipts. Preserve private access and avoid remote log destinations.

The read-only MCP server exposes `get_guard_metadata` and `evaluate_guard_demo`. The latter only checks fixed synthetic scenarios with the policy core. It cannot issue or install snapshots, read a database, sign receipts, or dispatch actions.

### Trust boundary and scope

The evidence issuer makes a bounded authenticity assertion about the snapshot and policy. Signatures cannot prove that measurements reflect reality or that the issuer was uncompromised. HMAC verifiers share secrets and can mint matching objects. Maintain key separation and store custody in a trusted service. Rotation and public verifiability require a separate protocol and migration. Operator-controlled time is sampled inside the transaction, and the maximum lifetime is one hour. Expiry is checked at the decision boundary. A consumer of an outbox must separately enforce expiry, idempotency and relevant external state. A server with another path to real actions can bypass Guard. Keep the database outside model-controlled storage and assume its disk and clock cannot be rolled back. Production RBAC, distributed consistency, audited key rotation and third-party review remain open.

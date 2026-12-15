import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir, cpus } from 'node:os';
import { join } from 'node:path';
import { randomBytes } from 'node:crypto';
import { GuardStore, signSnapshot } from './sdk.mjs';

const path = await mkdtemp(join(tmpdir(), 'guard-bench-'));
const clock = () => 1_800_000_000_000;
const options = { scope: 'bench', evidenceKey: randomBytes(32), receiptKey: randomBytes(32), clock };
const policy = { rule: 'all', clauses: [{ field: 'level', op: '>=', limit: 3 }] };
const records = [{ id: 'R1', field: 'level', value: 4, revision: 1, authority: 'verified' }];
const sample = signSnapshot({ scope: 'bench', revision: 1, issuedAt: clock(),
  expiresAt: clock() + 60_000, policy, records }, options.evidenceKey);
const rounds = 300;
function measure(file) {
  const store = new GuardStore(file, options);
  try {
    if (store.install(sample).verdict !== 'installed') throw Error('Benchmark install failed.');
    const latency = [];
    for (let i = -30; i < rounds; i++) {
      const request = { requestId: `request-${i}`, revision: 1, decision: 'approve', citations: ['R1'] };
      const start = performance.now();
      const result = store.submit(request);
      if (i >= 0) latency.push(performance.now() - start);
      if (result.verdict !== 'committed') throw Error('Benchmark admission failed.');
    }
    latency.sort((a, b) => a - b);
    return { rounds, p50_ms: latency[Math.floor((rounds - 1) * .5)], p95_ms: latency[Math.floor((rounds - 1) * .95)] };
  } finally { store.close(); }
}
try {
  console.log(JSON.stringify({ protocol: 'uncontended admission and signed outbox insert',
    cpu: cpus()[0]?.model, node: process.version, synchronous: 'FULL',
    memory: measure(':memory:'), localFile: measure(join(path, 'bench.sqlite')),
  }, null, 2));
} finally { await rm(path, { recursive: true, force: true }); }

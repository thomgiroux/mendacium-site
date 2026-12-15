import assert from 'node:assert/strict';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { randomBytes } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import test from 'node:test';
import { GuardStore, signSnapshot, verifyReceipt, verifySnapshot } from '../invariance/guard/sdk.mjs';

const policy = { rule: 'all', clauses: [{ field: 'count', op: '>=', limit: 2 }] };
const record = { id: 'reading', field: 'count', value: 2, revision: 1, authority: 'verified' };
const evidenceKey = randomBytes(32);
const receiptKey = randomBytes(32);
const issuedAt = 1000;
const raw = { scope: 'lab', revision: 1, issuedAt, expiresAt: 1100, policy, records: [record] };
const correct = { requestId: 'request', revision: 1, decision: 'approve', citations: ['reading'] };

test('signed evidence limits scope, freshness and tampering; receipts bind the decision and evidence', () => {
  let now = issuedAt;
  const store = new GuardStore(':memory:', { scope: 'lab', evidenceKey, receiptKey, clock: () => now });
  try {
    const signed = signSnapshot(raw, evidenceKey);
    assert.equal(verifySnapshot(signed, evidenceKey, 'another', now), false);
    assert.equal(verifySnapshot(signed, evidenceKey, 'lab', now - 1), false);
    assert.equal(verifySnapshot({ ...signed, records: [{ ...record, value: 0 }] }, evidenceKey, 'lab', now), false);
    assert.equal(store.install(signed).verdict, 'installed');
    assert.equal(store.submit({ ...correct, decision: 'reject' }).reason, 'decision-mismatch');
    assert.equal(store.receipt('request'), null);
    assert.equal(store.submit({ ...correct, citations: ['unseen'] }).reason, 'citation-mismatch');
    const first = store.submit(correct);
    assert.equal(first.verdict, 'committed');
    assert.equal(verifyReceipt(first.receipt, receiptKey), true);
    assert.equal(verifyReceipt(first.receipt, evidenceKey), false);
    assert.equal(verifyReceipt({ ...first.receipt, decision: 'reject' }, receiptKey), false);
    assert.equal(store.submit(correct).reason, 'duplicate-request');
    assert.equal(store.install(signed).reason, 'non-increasing-revision');
    now = raw.expiresAt;
    assert.equal(store.submit({ ...correct, requestId: 'expired' }).reason, 'unauthenticated-or-expired-evidence');
    assert.equal(store.receipt('expired'), null);
  } finally { store.close(); }
});

test('Python and JS enforce the same signed protocol and durable shared outbox', async () => {
  const directory = await mkdtemp(join(tmpdir(), 'mendacium-guard-'));
  const path = join(directory, 'outbox.sqlite');
  const options = { scope: 'lab', evidenceKey, receiptKey, clock: () => issuedAt };
  const first = new GuardStore(path, options);
  const second = new GuardStore(path, options);
  try {
    assert.equal(first.install(signSnapshot(raw, evidenceKey)).verdict, 'installed');
    const signed = signSnapshot({ ...raw, revision: 2, records: [
      record, { ...record, id: 'peer', value: 1 },
      { ...record, id: 'note', revision: 99, authority: 'unverified' },
    ] }, evidenceKey);
    const child = spawnSync('python3', ['-c', `
import json, sys
from invariance.guard.sdk import GuardStore, verify_snapshot
body = json.load(sys.stdin)
store = GuardStore(sys.argv[1], scope="lab", evidence_key=bytes.fromhex(body["e"]),
                   receipt_key=bytes.fromhex(body["r"]), clock=lambda: 1000)
assert verify_snapshot(body["snapshot"], bytes.fromhex(body["e"]), "lab", 1000)
assert store.install(body["snapshot"])["verdict"] == "installed"
print(json.dumps(store.submit({"requestId":"python","revision":2,"decision":"abstain","citations":["reading","peer"]})))
store.close()
`, path], { input: JSON.stringify({ snapshot: signed, e: evidenceKey.toString('hex'), r: receiptKey.toString('hex') }), encoding: 'utf8' });
    assert.equal(child.status, 0, child.stderr);
    const result = JSON.parse(child.stdout);
    assert.equal(result.verdict, 'committed');
    assert.ok(verifyReceipt(result.receipt, receiptKey));
    assert.equal(second.submit(correct).reason, 'stale-proposal');
    assert.equal(second.receipt('request'), null);
    assert.deepEqual(second.receipt('python'), result.receipt);
    assert.equal(first.submit({ requestId: 'python', revision: 2, decision: 'abstain', citations: ['peer', 'reading'] }).reason, 'duplicate-request');
  } finally {
    second.close();
    first.close();
    await rm(directory, { recursive: true, force: true });
  }
});

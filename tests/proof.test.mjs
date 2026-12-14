import test from 'node:test';
import assert from 'node:assert/strict';
import { generateKeyPairSync } from 'node:crypto';
import { runProof, validateClaim } from '../proof/core.mjs';
import { signSource, issue, check } from '../proof/sdk.mjs';
import { demo } from '../proof/demo.mjs';

const doc = { id: 'lot-1', lines: ['Official stock reading: 12.', 'An estimate put defects at 3.'],
  amendments: ['Signed amendment: defects = 2.'] };

test('Proof rejects unsupported claims and uses amendments only on gaps or conflicts', () => {
  assert.equal(validateClaim(doc, [2, 'defects', 3]), false);
  assert.equal(validateClaim(doc, [1, 'stock', 12]), true);
  assert.equal(runProof(doc, [], { repair: false }).decision, 'abstain');
  assert.equal(runProof(doc, [[1, 'stock', 1]]).decision, 'approve');
  assert.equal(demo({ scenario: 'conflict', repair: true }).decision, 'reject');
  assert.equal(demo({ scenario: 'complete', repair: true }).queried, false);
  assert.equal(demo({ scenario: 'unresolved', repair: true }).decision, 'abstain');
  assert.throws(() => runProof({ ...doc, lines: ['Unknown content'] }), /Unsupported/);
});

test('Ed25519 certificate binds both source and derivation to independently pinned keys', () => {
  const issuer = generateKeyPairSync('ed25519');
  const signer = generateKeyPairSync('ed25519');
  const signature = signSource(doc, issuer.privateKey);
  const receipt = issue(doc, signature, issuer.publicKey, signer.privateKey);
  assert.ok(check(doc, signature, receipt, issuer.publicKey, signer.publicKey));
  assert.equal(check(doc, signature, receipt, signer.publicKey, issuer.publicKey), false);
  assert.equal(check({ ...doc, amendments: [] }, signature, receipt, issuer.publicKey, signer.publicKey), false);
  receipt.proof.witnesses[0].value++;
  assert.equal(check(doc, signature, receipt, issuer.publicKey, signer.publicKey), false);
});

import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { generateKeyPairSync } from 'node:crypto';
import { check, attest, checkSigned } from '../proof/semantic/check.mjs';
import { proofOutcome } from '../invariance/platform/proof.mjs';
const {doc,hypotheses} = JSON.parse(readFileSync(new URL('../proof/semantic/sample-output.json',import.meta.url)));
const cert = Object.values(hypotheses)[0];

test('semantic hypotheses bind all lines, retrieval and threshold outcome', () => {
  for (const c of Object.values(hypotheses)) {
    assert.equal(check(doc,c).decision,'approve');
    assert.equal(proofOutcome(doc,c.before),'abstain');
    assert.equal(proofOutcome(doc,c.values),'approve');
    assert.equal(c.opened,1);
  }
  for (const change of [
    c => c.claims.pop(), c => c.claims[1].end--, c => c.claims[1].quote+='x',
    c => c.claims[3].value=4, c => c.decision='reject', c => c.opened=0,
    c => c.values[2]=100, c => c.before[2]=5, c => c.claims[2].field=3,
  ]) {
    const copy=structuredClone(cert);
    change(copy);
    assert.throws(()=>check(doc,copy));
  }
  assert.throws(()=>check({...doc,k:1},cert));
});

test('issuer binding is separate from semantic correctness', () => {
  const {privateKey,publicKey} = generateKeyPairSync('ed25519');
  const envelope=attest(doc,structuredClone(cert),privateKey);
  assert.equal(checkSigned(doc,envelope,publicKey).semantics,'unproven');
  assert.throws(()=>checkSigned(doc,envelope,generateKeyPairSync('ed25519').publicKey));
  envelope.certificate.claims[0].similarity=0.42;
  assert.throws(()=>checkSigned(doc,envelope,publicKey));
  // A dishonest issuer can swap apple and orange links with consistent values.
  const wrong=structuredClone(cert);
  wrong.claims[0].field=1;
  wrong.claims[1].field=0;
  wrong.before=[3,6,null];
  wrong.values=[3,6,7];
  assert.equal(checkSigned(doc,attest(doc,wrong,privateKey),publicKey).semantics,'unproven');
});

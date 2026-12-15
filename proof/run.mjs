import { generateKeyPairSync } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseAnswer, runProof, validateClaim } from './core.mjs';
import { issue, signSource, check } from './sdk.mjs';
import { assess } from '../invariance/guard/guard.mjs';
import { policy } from './core.mjs';

const [root, log, output] = process.argv.slice(2);
const docs = JSON.parse(readFileSync(join(root, 'held-docs.json')));
const replies = readFileSync(log, 'utf8').trim().split('\n').map(JSON.parse);
if (docs.length !== replies.length) throw Error('Missing predictions.');
const issuer = generateKeyPairSync('ed25519');
const signer = generateKeyPairSync('ed25519');
const raw = key => key.export({ type: 'spki', format: 'der' }).subarray(-32).toString('hex');

function guardOnly(reply) {
  const claims = reply.claims;
  if (!claims.every(c => Array.isArray(c) && c.length === 3 && Number.isSafeInteger(c[0]))) return 'abstain';
  const records = claims.map(([i, field, value]) =>
    ({ id: 'L' + i, field, value, authority: 'verified', revision: 1 }));
  const result = assess(policy, { epoch: 'v1', records }, { epoch: 'v1', decision: reply.decision,
    citations: records.map(r => r.id) }, 'v1');
  return result.verdict === 'allow' ? reply.decision : 'abstain';
}
function fromProof(proof) {
  return { decision: proof.decision, claims: proof.witnesses.filter(w => w.revision === 1)
    .map(w => [w.line, w.field, w.value]) };
}
function measure(fn) {
  const start = performance.now();
  const result = fn();
  return { ...result, ms: performance.now() - start };
}
const records = docs.map((doc, index) => {
  const logged = replies[index];
  if (logged.id !== doc.id) throw Error('Prediction order mismatch.');
  const reply = parseAnswer(logged.text);
  const signature = signSource(doc, issuer.privateKey);
  const arms = {
    raw: { ...reply, ms: 0 },
    guard: measure(() => ({ decision: guardOnly(reply), claims: reply.claims })),
    deterministic: measure(() => fromProof(runProof(doc, [], { repair: false }))),
    deterministic_repair: measure(() => fromProof(runProof(doc))),
    validated_model: measure(() => {
      const supported = reply.claims.filter(c => validateClaim(doc, c));
      try {
        return fromProof(runProof(doc, supported, { supplement: false }));
      } catch {
        return { decision: 'abstain', claims: supported };
      }
    }),
    hybrid: measure(() => {
      const receipt = issue(doc, signature, issuer.publicKey, signer.privateKey, reply.claims);
      if (!check(doc, signature, receipt, issuer.publicKey, signer.publicKey)) throw Error('Invalid receipt.');
      return { ...fromProof(receipt.proof), receipt };
    }),
  };
  return { id: doc.id, signature, arms, inferenceMs: logged.ms, stop: logged.stop };
});
writeFileSync(output, JSON.stringify({ issuer: raw(issuer.publicKey), signer: raw(signer.publicKey), records }),
  { flag: 'wx', mode: 0o600 });

import { proofOutcome } from '../../invariance/platform/proof.mjs';
import { createInterface } from 'node:readline';
import { check } from './check.mjs';
let count=0;
for await (const line of createInterface({input:process.stdin})) {
  const {doc,certificate,key} = JSON.parse(line);
  check(doc,certificate);
  if (proofOutcome(doc,key.values) !== key.decision || proofOutcome(doc,certificate.values) !== certificate.decision) throw new Error("Invariance mismatch");
  count++;
}
if (!count) throw new Error('empty stream');
console.log(count,'conditional certificates replayed');

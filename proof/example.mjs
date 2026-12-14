import { generateKeyPairSync } from 'node:crypto';
import { signSource, issue } from './sdk.mjs';

const doc = { id: 'lot-9901', lines: ['Official stock reading: 12.', 'Official defects reading: 2.',
  'Official defects reading: 4.'], amendments: ['Signed amendment: defects = 3.'] };
const issuer = generateKeyPairSync('ed25519');
const signer = generateKeyPairSync('ed25519');
const signature = signSource(doc, issuer.privateKey);
const receipt = issue(doc, signature, issuer.publicKey, signer.privateKey);
const raw = key => key.export({ type: 'spki', format: 'der' }).subarray(-32).toString('hex');
console.log(JSON.stringify({ doc, signature, receipt,
  issuer: raw(issuer.publicKey), signer: raw(signer.publicKey) }, null, 2));

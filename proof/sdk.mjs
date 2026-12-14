import { createHash, sign, verify } from 'node:crypto';
import { isDeepStrictEqual } from 'node:util';
import { runProof, validate } from './core.mjs';

function sourceBytes(doc) {
  validate(doc);
  return Buffer.from(JSON.stringify(['proof-source-v1', doc.id, doc.lines, doc.amendments]));
}
export function signSource(doc, issuerKey) {
  if (issuerKey.asymmetricKeyType !== 'ed25519') throw Error('Expected Ed25519 source key.');
  return sign(null, sourceBytes(doc), issuerKey).toString('hex');
}
function authenticate(bytes, signature, key) {
  return key?.asymmetricKeyType === 'ed25519' && key.type === 'public' &&
    typeof signature === 'string' && /^[a-f0-9]{128}$/.test(signature) &&
    verify(null, bytes, key, Buffer.from(signature, 'hex'));
}
function certificate(doc, claims) {
  return { ...runProof(doc, claims), sourceSha256: createHash('sha256').update(sourceBytes(doc)).digest('hex') };
}
const receiptBytes = proof => Buffer.from(JSON.stringify(['proof-receipt-v1', proof]));

export function issue(doc, signature, issuerPublic, receiptPrivate, claims = []) {
  if (!authenticate(sourceBytes(doc), signature, issuerPublic)) throw Error('Untrusted source.');
  if (receiptPrivate.asymmetricKeyType !== 'ed25519') throw Error('Expected Ed25519 receipt key.');
  const proof = certificate(doc, claims);
  return { proof, signature: sign(null, receiptBytes(proof), receiptPrivate).toString('hex') };
}

export function check(doc, sourceSignature, receipt, issuerPublic, receiptPublic) {
  try {
    if (!authenticate(sourceBytes(doc), sourceSignature, issuerPublic)) return false;
    const expected = certificate(doc, []);
    return isDeepStrictEqual(receipt.proof, expected) &&
      authenticate(receiptBytes(expected), receipt.signature, receiptPublic);
  } catch {
    return false;
  }
}

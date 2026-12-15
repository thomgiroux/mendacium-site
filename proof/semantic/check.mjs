// Independent replay against the caller's document. Never authorizes an action.
import { createHash, verify, sign } from 'node:crypto';
import { resolve } from '../../invariance/guard/guard.mjs';

function canonical(x) {
  if (Array.isArray(x)) return '[' + x.map(canonical).join(',') + ']';
  if (x && typeof x === 'object')
    return '{' + Object.keys(x).sort().map(k => JSON.stringify(k) + ':' + canonical(x[k])).join(',') + '}';
  return JSON.stringify(x);
}

function reading(line) {
  const numbers = line.match(/[0-9]+/g) ?? [];
  if (numbers.length !== 1 || numbers[0].length > 9 || /[-+~<>]\s*\d|\d%/u.test(line)) return null;
  const uncertain = new Set('not no never possibly about estimated roughly unclear unknown perhaps under over'.split(' '));
  return line.toLowerCase().split(/[^a-z0-9_]+/).some(t => uncertain.has(t)) ? null : Number(numbers[0]);
}

function requireValid(ok) {
  if (!ok) throw new Error('Invalid evidence or policy');
}

export function check(doc, cert) {
  const hash = createHash('sha256').update(canonical(doc)).digest('hex');
  requireValid(cert.version === 'proof-0.2' && cert.document === hash);
  requireValid([1,2,3].includes(doc.k) && doc.labels.length === 3 && new Set(doc.labels).size === 3 &&
    doc.clauses.length === 3 && doc.clauses.every((c,i) => c.field === 'f'+i && ['<=','>='].includes(c.op)));
  const sources = [[-1, doc.primary]];
  const idx = cert.opened;
  if (idx !== null) {
    requireValid(Number.isInteger(idx) && idx >= 0 && idx < doc.archive.length);
    sources.push([idx, doc.archive[idx].text]);
  }
  const fields = [[],[],[]];
  let pos = 0;
  for (const [id,text] of sources) {
    let offset = 0;
    const replaced = new Set();
    for (const line of text.split('\n')) {
      const c = cert.claims[pos++];
      const end = offset + Buffer.byteLength(line);
      requireValid(c.source === id && c.quote === line && c.start === offset && c.end === end &&
        c.value === reading(line) && [null,0,1,2].includes(c.field) &&
        Number.isFinite(c.similarity) && Math.abs(c.similarity) <= 1.00001);
      if (c.field !== null) {
        if (id >= 0 && !replaced.has(c.field)) fields[c.field] = [];
        replaced.add(c.field);
        fields[c.field].push(c.value);
      }
      offset = end + 1;
    }
    const values = fields.map(a => new Set(a).size === 1 ? a[0] : null);
    if (id === -1) requireValid(canonical(cert.before) === canonical(values) && (idx === null || values.includes(null)));
    if (sources.at(-1)[0] === id) requireValid(canonical(cert.values) === canonical(values));
  }
  requireValid(pos === cert.claims.length);
  // Guard verifies each structured atom. Enumerate all completions of unknowns.
  const atoms = doc.clauses.map((clause,i) => {
    const records = cert.values[i] === null ? [] : [{id:'r'+i, field:clause.field,
      value:cert.values[i], revision:1, authority:'verified'}];
    const result = resolve({rule:'all', clauses:[clause]}, {epoch:hash, records}, hash);
    requireValid(result.verdict === 'resolved');
    return result.decision;
  });
  const answers = new Set();
  for (let mask=0; mask<8; mask++) {
    const votes = atoms.filter((a,i) => a === 'approve' || (a === 'abstain' && (mask & (1<<i))));
    answers.add(votes.length >= doc.k ? 'approve' : 'reject');
  }
  const decision = answers.size === 1 ? [...answers][0] : 'abstain';
  requireValid(cert.decision === decision);
  return {decision, binding:'checked', semantics:'unproven', authenticity:'unsigned'};
}

// Caller pins a trusted issuer separately. The signature covers mappings and retrieval as assertions.
export function checkSigned(doc, envelope, trustedKey) {
  requireValid(trustedKey.type === 'public' && trustedKey.asymmetricKeyType === 'ed25519');
  requireValid(verify(null, Buffer.from('Mendacium Proof 0.2\n'+canonical(envelope.certificate)),
    trustedKey, Buffer.from(envelope.signature,'base64')));
  return {...check(doc,envelope.certificate), authenticity:'issuer-signature-valid'};
}

export function attest(doc, certificate, issuer) {
  check(doc,certificate);
  requireValid(issuer.type === 'private' && issuer.asymmetricKeyType === 'ed25519');
  const message = Buffer.from('Mendacium Proof 0.2\n'+canonical(certificate));
  return {certificate, signature:sign(null,message,issuer).toString('base64')};
}

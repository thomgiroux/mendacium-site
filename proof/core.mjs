import { resolve, assess } from '../invariance/guard/guard.mjs';

export const policy = { rule: 'all', clauses: [
  { field: 'stock', op: '>=', limit: 10 }, { field: 'defects', op: '<=', limit: 2 },
] };
const fields = policy.clauses.map(c => c.field);
export const actions = ['approve', 'reject', 'abstain'];

export function parseAnswer(text) {
  try {
    const parsed = JSON.parse(text.trim().replace(/^```(?:json)?\s*([\s\S]*?)\s*```$/i, '$1'));
    return { decision: actions.includes(parsed.decision) ? parsed.decision : null,
      claims: Array.isArray(parsed.claims) ? parsed.claims : [] };
  } catch {
    return { decision: null, claims: [] };
  }
}

// Candidate finder sees a field and a number. The independent checker below
// enforces sentence-level provenance and excludes unofficial mentions.
export function candidates(lines) {
  return lines.flatMap((line, i) => {
    const field = fields.find(name => line.includes(name));
    const value = line.match(/\d+/);
    return field && value ? [[i + 1, field, Number(value[0])]] : [];
  });
}

export function validate(doc) {
  if (!/^lot-[0-9]{1,6}$/.test(doc.id) || typeof doc.id !== 'string' ||
      !Array.isArray(doc.lines) || doc.lines.length > 128 ||
      !Array.isArray(doc.amendments) || doc.amendments.length > 8 ||
      ![...doc.lines, ...doc.amendments].every(line => typeof line === 'string' && /^[ -~]{1,300}$/.test(line))) {
    throw Error('Expected a bounded simulated lot document.');
  }
}

// Closed vocabulary for the synthetic language. Unknown constructions fail closed.
function reading(line, amendment) {
  const match = amendment
    ? line.match(/^Signed amendment: (stock|defects) = (\d{1,3})\.$/)
    : line.match(/^Official (stock|defects) reading: (\d{1,3})\.$/) ??
      line.match(/^After recounting, our inspector recorded (stock|defects) at (\d{1,3})\.$/);
  if (match) return [match[1], Number(match[2])];
  const counted = !amendment && line.match(/^The clerk counted (\d{1,3}) units of (stock|defects) during inspection\.$/);
  if (counted) return [counted[2], Number(counted[1])];
  if (!amendment && /^(An estimate put (stock|defects) at \d+|The archive filed this note under batch \d+)\.$/.test(line)) return null;
  throw Error('Unsupported syntax in trusted document.');
}

export function validateClaim(doc, claim, amendment = false) {
  if (!Array.isArray(claim) || claim.length !== 3 || !Number.isSafeInteger(claim[0])) return false;
  const line = (amendment ? doc.amendments : doc.lines)[claim[0] - 1];
  if (!line) return false;
  const fact = reading(line, amendment);
  return Boolean(fact && fact[0] === claim[1] && fact[1] === claim[2]);
}

function proofRows(doc, claims, amendment = false) {
  const source = amendment ? doc.amendments : doc.lines;
  const supported = new Set(claims.filter(c => validateClaim(doc, c, amendment)).map(c => c[0]));
  const rows = [];
  source.forEach((line, index) => {
    const fact = reading(line, amendment);
    if (!fact) return;
    if (!supported.has(index + 1)) throw Error('Incomplete extraction.');
    rows.push({ id: (amendment ? 'A' : 'L') + (index + 1), field: fact[0], value: fact[1],
      revision: amendment ? 2 : 1, authority: 'verified' });
  });
  return rows;
}

export function runProof(doc, proposals = [], { repair = true, supplement = true } = {}) {
  validate(doc);
  const claims = supplement ? [...proposals, ...candidates(doc.lines)] : proposals;
  const rows = proofRows(doc, claims);
  const gaps = fields.filter(field => !rows.some(row => row.field === field));
  const conflicts = fields.filter(field => new Set(rows.filter(r => r.field === field).map(r => r.value)).size > 1);
  const queried = repair && (gaps.length > 0 || conflicts.length > 0);
  if (queried) rows.push(...proofRows(doc, candidates(doc.amendments), true));
  const epoch = queried ? 'v2' : 'v1';
  const snapshot = { epoch, records: rows };
  const resolved = resolve(policy, snapshot, epoch);
  const { decision, citations } = resolved;
  const check = assess(policy, snapshot, { decision, citations, epoch }, epoch);
  if (check.verdict !== 'allow') throw Error('Policy verification failed.');
  const witnesses = rows.map(row => {
    const line = Number(row.id.slice(1));
    const quote = (row.revision === 1 ? doc.lines : doc.amendments)[line - 1];
    return { ...row, line, quote };
  });
  return { version: 'proof-0.1', lot: doc.id, policy, gaps, conflicts, queried,
    decision, citations, witnesses };
}

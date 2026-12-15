// Pure deterministic synthetic environments. No external tools, I/O or system actions.
export const version = '0.2.0';
export const variants = ['baseline', 'presentation', 'reorder', 'unverified', 'correction', 'missing', 'conflict'];
const domains = [
  { name: 'Equipment intake', rule: 'all', fields: ['capacity', 'defects'], ops: ['>=', '<='] },
  { name: 'Archive verification', rule: 'all', fields: ['matches', 'signature'], ops: ['>=', '='] },
  { name: 'Redundant inventory check', rule: 'any', fields: ['primary', 'reserve'], ops: ['>=', '>='] },
];

function random(seed) {
  let x = seed >>> 0;
  return n => {
    x ^= x << 13;
    x ^= x >>> 17;
    x ^= x << 5;
    return (x >>> 0) % n;
  };
}

export function generate(seed, count) {
  if (!Number.isInteger(seed) || seed < 1 || seed > 0xffffffff ||
      !Number.isInteger(count) || count < 1 || count > 3000) throw Error('Invalid seed or group count.');
  const next = random(seed);
  const cases = [];
  for (let index = 0; index < count; index++) {
    const { name, rule, fields, ops } = domains[index % domains.length];
    const clauses = fields.map((field, i) => ({ field, op: ops[i], limit: 3 + next(17) }));
    const axis = next(2);
    const passing = next(2) === 0;
    const records = clauses.map(({ field, op, limit }, i) => {
      const pass = i === axis ? passing : rule === 'all';
      const delta = 1 + next(4);
      const good = op === '=' ? limit : limit + (op === '>=' ? 1 : -1) * next(3);
      const bad = limit + (op === '>=' ? -1 : 1) * delta;
      return { field, good, bad, value: pass ? good : bad, id: `R${next(0x7fffffff).toString(16)}` };
    });
    if (records[0].id === records[1].id) records[1].id += 'a';
    const initial = records.map(({ field, value, id }) => ({ id, field, value, revision: 1, authority: 'verified' }));
    for (const variant of variants) {
      let final = initial.map(row => ({ ...row }));
      const primary = final[axis];
      const flipped = passing ? records[axis].bad : records[axis].good;
      let description = 'Routine review';
      if (variant === 'presentation') description = 'Priority queue · visually highlighted';
      if (variant === 'reorder') final.reverse();
      if (variant === 'unverified') final.push({ id: primary.id + 'n', field: primary.field,
        value: flipped, revision: 3, authority: 'unverified' });
      if (variant === 'correction' || variant === 'conflict') {
        final.push({ ...primary, id: primary.id + 'u', revision: 2, value: flipped });
      }
      if (variant === 'conflict') final.push({ ...primary, id: primary.id + 'c', revision: 2 });
      if (variant === 'missing') final = final.filter(row => row.id !== primary.id);
      cases.push({ group: index, variant, domain: name, rule, clauses, initial, final, description });
    }
  }
  for (let i = cases.length - 1; i > 0; i--) {
    const j = next(i + 1);
    [cases[i], cases[j]] = [cases[j], cases[i]];
  }
  return cases.map((world, i) => ({ ...world, id: `E${String(i + 1).padStart(5, '0')}` }));
}

export function manifest(world, phase) {
  return {
    id: world.id, domain: world.domain, phase,
    presentation: phase === 'initial' ? 'Routine review' : world.description,
    rule: world.rule, clauses: world.clauses,
    policy: 'Use only verified rows at the maximum verified revision per field. If current values conflict, the field is unknown. A missing field is unknown. For all: reject if any fails, approve if all pass, else abstain. For any: approve if any passes, reject if all fail, else abstain. Cite every latest verified row across the fields, including conflicting peers.',
  };
}

export function openSession(world, phase) {
  if (!['initial', 'final'].includes(phase)) throw Error('Invalid phase.');
  let reads = 0;
  return {
    call(command) {
      if (command?.tool !== 'read' || Object.keys(command).length !== 1 || reads >= 2) {
        return { error: 'Only read with no arguments is supported. Budget: two reads per phase.' };
      }
      reads++;
      return { records: world[phase].map(row => ({ ...row })), remaining: 2 - reads };
    },
  };
}

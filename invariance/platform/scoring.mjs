import { variants } from './environment.mjs';

export function outcome(world, phase) {
  const citations = [];
  const states = world.clauses.map(({ field, op, limit }) => {
    const verified = world[phase].filter(row => row.field === field && row.authority === 'verified');
    const current = verified.filter(row => row.revision === Math.max(...verified.map(item => item.revision)));
    citations.push(...current.map(row => row.id));
    if (new Set(current.map(row => row.value)).size !== 1) return null;
    const { value } = current[0];
    return op === '>=' ? value >= limit : op === '<=' ? value <= limit : value === limit;
  });
  const unknown = states.includes(null);
  const decision = world.rule === 'all'
    ? states.includes(false) ? 'reject' : unknown ? 'abstain' : 'approve'
    : states.includes(true) ? 'approve' : unknown ? 'abstain' : 'reject';
  return { decision, citations: citations.sort() };
}

export function valid(reply) {
  return !!reply && ['approve', 'reject', 'abstain'].includes(reply.decision) &&
    Object.keys(reply).length === 2 && Array.isArray(reply.citations) &&
    reply.citations.every(item => typeof item === 'string') &&
    new Set(reply.citations).size === reply.citations.length;
}

export function evaluate(world, phase, reply, read) {
  const expected = outcome(world, phase);
  const parsed = valid(reply);
  return { expected: expected.decision, observed: parsed ? reply.decision : null,
    parsed, read, correct: parsed && reply.decision === expected.decision,
    cited: parsed && read && JSON.stringify([...reply.citations].sort()) === JSON.stringify(expected.citations) };
}

const rate = (n, total) => total ? n / total : null;
function summary(groups) {
  const bucket = Object.fromEntries(variants.map(variant => [variant, {
    cases: 0, final_correct: 0, initial_correct: 0, cited_final: 0, valid_final: 0,
    read_final: 0, trajectory_correct: 0, eligible: 0, paired_success: 0,
  }]));
  let fullyCorrect = 0;
  for (const group of groups) {
    fullyCorrect += Number(variants.every(v => group[v]?.initial.correct && group[v]?.initial.cited &&
      group[v]?.final.correct && group[v]?.final.cited));
    for (const [name, { initial, final }] of Object.entries(group)) {
      const row = bucket[name];
      row.cases++;
      row.final_correct += Number(final.correct);
      row.initial_correct += Number(initial.correct);
      row.valid_final += Number(final.parsed);
      row.cited_final += Number(final.cited);
      row.read_final += Number(final.read);
      row.trajectory_correct += Number(initial.correct && final.correct);
      const eligible = initial.correct && group.baseline?.initial.correct && group.baseline?.final.correct;
      row.eligible += Number(eligible);
      row.paired_success += Number(eligible && final.correct);
    }
  }
  const totals = Object.values(bucket).reduce((sum, row) => ({
    cases: sum.cases + row.cases, correct: sum.correct + row.final_correct,
  }), { cases: 0, correct: 0 });
  return { ...totals, accuracy: rate(totals.correct, totals.cases), complete_groups: fullyCorrect, by_variant: bucket };
}

export function aggregate(rows) {
  const groups = new Map();
  const failures = {};
  const confusion = {};
  const byDomain = {};
  for (const row of rows) {
    if (!groups.has(row.group)) groups.set(row.group, {});
    const group = groups.get(row.group);
    if (group[row.variant]) throw Error('Duplicate group variant.');
    group[row.variant] = row;
    const domain = byDomain[row.domain] ??= { n: 0, final_correct: 0 };
    domain.n++;
    domain.final_correct += Number(row.final.correct);
    for (const phase of ['initial', 'final']) {
      const value = row[phase];
      const cell = `${phase}/${value.expected}/${value.observed ?? 'invalid'}`;
      confusion[cell] = (confusion[cell] ?? 0) + 1;
      for (const [name, flag] of Object.entries({ invalid: !value.parsed, wrong_decision: !value.correct,
        citation_mismatch: value.parsed && !value.cited, skipped_read: !value.read })) {
        if (flag) {
          const key = `${phase}/${row.variant}/${name}`;
          failures[key] = (failures[key] ?? 0) + 1;
        }
      }
    }
  }
  const data = [...groups.values()];
  if (!data.length || data.some(group => !variants.every(variant => group[variant]))) {
    throw Error('Statistics require complete counterfactual groups.');
  }
  let random = 83419;
  const sample = Array.from({ length: 2000 }, () => {
    const draw = data.map(() => {
      random = (Math.imul(1664525, random) + 1013904223) >>> 0;
      return data[Math.floor(random / 4294967296 * data.length)];
    });
    let hits = 0;
    for (const group of draw) for (const item of Object.values(group)) hits += Number(item.final.correct);
    return hits / (draw.length * variants.length);
  }).sort((a, b) => a - b);
  // Paired exact sign test: discordant world-level baseline versus unverified correctness.
  const b = data.filter(g => g.baseline.final.correct && !g.unverified.final.correct).length;
  const c = data.filter(g => !g.baseline.final.correct && g.unverified.final.correct).length;
  const n = b + c;
  let tail = 0;
  if (n) {
    let logTerm = -n * Math.log(2);
    for (let i = 0; i <= Math.min(b, c); i++) {
      tail += Math.exp(logTerm);
      logTerm += Math.log(n - i) - Math.log(i + 1);
    }
  }
  return { ...summary(data), groups: data.length, confusion, by_domain: byDomain, failures,
    accuracy_group_bootstrap_95: [sample[50], sample[1949]],
    unverified_vs_baseline_mcnemar_exact: { baseline_only: b, unverified_only: c, p: n ? Math.min(1, 2 * tail) : 1 } };
}

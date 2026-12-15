import { assess, resolve } from './guard.mjs';
export const scenarios = ['verified', 'correction', 'unverified', 'conflict', 'stale'];

export function runDemo({ scenario, decision, evidence }) {
  if (!scenarios.includes(scenario)) throw Error('Unknown demo scenario.');
  const policy = { rule: 'all', clauses: [{ field: 'capacity', op: '>=', limit: 5 }] };
  const records = [{ id: 'r1', field: 'capacity', value: 7, revision: 1, authority: 'verified' }];
  if (['correction', 'unverified', 'conflict', 'stale'].includes(scenario)) {
    records.push({ id: 'r2', field: 'capacity', value: 3, revision: 2,
      authority: scenario === 'unverified' ? 'unverified' : 'verified' });
  }
  if (scenario === 'conflict') records.push({ id: 'r3', field: 'capacity', value: 6, revision: 2, authority: 'verified' });
  const epoch = records.length > 1 ? 'v2' : 'v1';
  const snapshot = { epoch, records };
  const expected = resolve(policy, snapshot, epoch);
  const proposal = { epoch: scenario === 'stale' ? 'v1' : epoch, decision,
    citations: evidence === 'current' ? expected.citations : evidence === 'old' ? ['r1'] : ['unseen'] };
  return { scenario, policy, snapshot, proposal, expectedDecision: expected.decision,
    ...assess(policy, snapshot, proposal, epoch), mode: 'simulation_only' };
}

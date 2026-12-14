import { runProof } from './core.mjs';

export function demo({ scenario, repair }) {
  const lines = ['The clerk counted 13 units of stock during inspection.', 'An estimate put defects at 6.'];
  if (scenario !== 'missing') lines.push('After recounting, our inspector recorded defects at 1.');
  if (scenario === 'conflict') lines.push('The clerk counted 4 units of defects during inspection.');
  const amendments = scenario === 'unresolved' ? [] : ['Signed amendment: defects = 3.'];
  if (scenario === 'unresolved') lines.pop();
  const doc = { id: 'lot-101', lines, amendments };
  const result = runProof(doc, [], { repair });
  return { lines, ...result, mode: 'synthetic_unsigned_demo' };
}

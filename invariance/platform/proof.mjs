// Replay threshold policies as a disjunction of minimal sufficient coalitions.
// Invariance's original all/any oracle remains unchanged.
import { outcome } from './scoring.mjs';

export function proofOutcome(doc, values) {
  const rows = values.flatMap((value,i) => value === null ? [] :
    [{id:'slot'+i, revision:1, authority:'verified', field:doc.clauses[i].field, value}]);
  const results = [];
  for (let mask=1; mask<8; mask++) {
    const clauses = doc.clauses.filter((_,i) => mask & (1<<i));
    if (clauses.length === doc.k) results.push(outcome({rule:'all',clauses,rows}, 'rows').decision);
  }
  if (!results.length) throw new Error('Unsupported policy');
  return results.includes('approve') ? 'approve' : results.includes('abstain') ? 'abstain' : 'reject';
}

import { createInterface } from 'node:readline';
import assert from 'node:assert/strict';
import { check } from '../../proof/semantic/check.mjs';
import { proofOutcome } from '../../invariance/platform/proof.mjs';
import { resolve } from '../../invariance/guard/guard.mjs';

function decide(doc, values, family) {
  if (family === 'threshold') return proofOutcome(doc, values);
  const atoms = doc.clauses.map((c,i) => {
    const records = values[i] === null ? [] :
      [{id:'r'+i, field:c.field, value:values[i], authority:'verified',revision:1}];
    const state = resolve({rule:'all',clauses:[c]}, {epoch:'trial',records},'trial');
    assert.equal(state.verdict,'resolved');
    return state.decision === 'abstain' ? [false,true] : [state.decision === 'approve'];
  });
  const answers = new Set();
  for (const a of atoms[0]) for (const b of atoms[1]) for (const c of atoms[2]) {
    const n = Number(a)+Number(b)+Number(c);
    const result = {exception:(a||b)&&!c,override:a||(b&&!c),fallback:a||(b&&c),mandatory:a&&(b||c),exactly_one:n===1,unanimity:n===0||n===3}[family];
    assert.equal(typeof result,'boolean');
    answers.add(result ? 'approve':'reject');
  }
  return answers.size === 1 ? [...answers][0] : 'abstain';
}

let count=0;
for await (const line of createInterface({input:process.stdin})) {
  const {doc,key,view,hash,pred,decision,nli}=JSON.parse(line);
  const {claims,opened}=pred;
  const source=doc.primary.split('\n');
  if (opened!==null) source.push(doc.archive[opened].text);
  assert.deepEqual(claims.map(c=>c.original),source);
  const collect = amendment => doc.labels.map((_,i)=>{
    const rows=claims.filter(x=>x.field===i);
    const latest=amendment && rows.some(x=>x.source>=0);
    const found=new Set(rows.filter(x=>(x.source>=0)===latest).map(x=>x.value));
    return found.size===1 ? [...found][0] : null;
  });
  const values=collect(true);
  check(view,{version:'proof-0.2',document:hash,claims,opened,before:collect(false),values,
    decision:proofOutcome(doc,values)});
  const kept=[...values];
  for (const c of claims) {
    if (nli && c.field!==null && c.value!==null && values[c.field]===c.value) {
      assert.ok(['contradiction','entailment','neutral'].includes(c.nli));
      if (c.nli!=='entailment') kept[c.field]=null;
    } else assert.equal(c.nli,undefined);
  }
  assert.deepEqual(kept,pred.values);
  assert.equal(decide(doc,key.values,key.family),key.decision);
  assert.equal(decide(doc,kept,key.family),decision);
  count++;
}
assert.equal(count,4944);
console.log(count,'traces checked with Proof, Guard and Invariance');

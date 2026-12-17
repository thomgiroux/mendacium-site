import {runProof} from '../proof/core.mjs';
import {resolve, assess} from '../invariance/guard/guard.mjs';
import {readFileSync} from 'node:fs';
const actions=['approve','reject','abstain'];
const code=d=>'ABC'[actions.indexOf(d)];
const input=JSON.parse(readFileSync(0,'utf8'));
console.log(JSON.stringify(input.map(({c,answer,hit})=>{
  const field=c.real?'mag':'stock';
  const row=(id,field,value,revision=1,authority='verified')=>({id,field,value,revision,authority});
  const records=[row('a',field,c.old)];
  const clauses=[{field,op:'>=',limit:c.limit}];
  if(!c.real){
    records.push(row('b','defects',1));
    clauses.push({field:'defects',op:'<=',limit:2});
  }
  records.push(row('c',field,c.new,c.change==='replace'?2:1,c.change==='estimate'?'unverified':'verified'));
  const policy={rule:'all',clauses},snapshot={epoch:'now',records};
  const expected=resolve(policy,snapshot,'now');
  const verdict=assess(policy,snapshot,{epoch:'now',decision:actions['ABC'.indexOf(answer)],citations:expected.citations},'now');
  // Without retrieval, force a hold outside the decision check.
  const guard=hit && verdict.verdict==='allow'?answer:'C';
  let proof=null;
  if(!c.real){
    const lines=[...c.lines];
    if(c.change==='estimate') lines.push('An estimate put stock at '+c.new+'.');
    else if(c.change==='replace')lines[0]='Official stock reading: '+c.new+'.';
    else lines.push('Official stock reading: '+c.new+'.');
    const result=runProof({id:'lot-'+c.i,lines,amendments:[]});
    proof=hit?code(result.decision):'C';
  }
  return {guard,proof,reference:code(expected.decision)};
})));

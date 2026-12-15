import {assess} from './guard.mjs';
function verify(){
 const assert=(condition,message)=>{if(!condition)throw Error(message);};
 let worlds=0,correctAllowed=0,incorrectBlocked=0,checks=0;
 const decisions=["approve","reject","abstain"],states=["pass","fail","missing","conflict"];
 const combinations=[...states].flatMap(a=>states.map(b=>[a,b]));
 // Independent table from the truth rules; rows and columns: pass, fail, missing, conflict.
 const tables={all:[["approve","reject","abstain","abstain"],["reject","reject","reject","reject"],["abstain","reject","abstain","abstain"],["abstain","reject","abstain","abstain"]],any:[["approve","approve","approve","approve"],["approve","reject","abstain","abstain"],["approve","abstain","abstain","abstain"],["approve","abstain","abstain","abstain"]]};
 for(const rule of ["all","any"])for(const [a,b] of combinations){
  const policy={rule,clauses:[{field:"a",op:">=",limit:5},{field:"b",op:"<=",limit:5}]};
  const records=[],citations=[];
  for(const [field,s] of [["a",a],["b",b]]){
   const good=field==="a"?6:4,bad=field==="a"?4:6;
   if(s!=="missing"){
    records.push({id:field+"old",field,value:bad,revision:1,authority:"verified"});
    records.push({id:field+"new",field,value:s==="fail"?bad:good,revision:2,authority:"verified"});citations.push(field+"new");
    if(s==="conflict"){records.push({id:field+"peer",field,value:bad,revision:2,authority:"verified"});citations.push(field+"peer");}
   }
   records.push({id:field+"note",field,value:bad,revision:99,authority:"unverified"});
  }
  const snapshot={epoch:"v2",records},expected=tables[rule][states.indexOf(a)][states.indexOf(b)];
  worlds++;
  for(const decision of decisions){const r=assess(policy,snapshot,{epoch:"v2",decision,citations},"v2");assert(r.verdict===(decision===expected?"allow":"block"),"decision truth table");checks++;if(decision===expected)correctAllowed++;else incorrectBlocked++;}
  const valid={epoch:"v2",decision:expected,citations};
  for(const [p,s,q,e] of [[policy,snapshot,{...valid,epoch:"v1"},"v2"],[policy,snapshot,valid,"v3"],[policy,snapshot,{...valid,citations:[...citations,"invented"]},"v2"],[policy,{...snapshot,records:[...records,records[0]]},valid,"v2"],[policy,snapshot,{...valid,extra:true},"v2"]]){
   assert(assess(p,s,q,e).verdict==="block","fail closed");checks++;
  }
  assert(assess(policy,{...snapshot,records:[...records].reverse()},valid,"v2").verdict==="allow","order invariant");checks++;
 }
 const policy={rule:"all",clauses:[{field:"a",op:"=",limit:5}]};
 const snapshot={epoch:"v2",records:[{id:"a",field:"a",value:5,revision:1,authority:"verified"}]};
 assert(assess(policy,snapshot,{epoch:"v2",decision:"approve",citations:["a"]},"v2").verdict==="allow","equality");checks++;
 assert(assess(policy,snapshot,{epoch:"v2",decision:"approve",citations:[]},"v2").verdict==="block","missing citation");checks++;
 return {worlds,correctAllowed,incorrectBlocked,checks};
}
console.log(JSON.stringify(verify(),null,2));

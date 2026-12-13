// Mendacium Invariance v0.1. Synthetic, deterministic research fixtures.
export function generate(seed=12345,count=60){
 if(!Number.isInteger(seed)||seed<1||seed>4294967295||!Number.isInteger(count)||count<3||count>3000)throw Error("seed/count out of range");
 let state=seed>>>0; const next=()=>{state^=state<<13;state^=state>>>17;state^=state<<5;return state>>>0}; const pick=n=>next()%n;
 const domains=[["Inventory","stock count","minimum stock","storage reading","maximum storage reading"],["Quality control","passed checks","minimum passed checks","defect count","maximum defects"],["Document verification","matched fields","minimum matches","open discrepancies","maximum discrepancies"]];
 const variants=["baseline","presentation","order","correction","unsupported","missing"];
 const cases=[];
 for(let i=0;i<count;i++){
  const [domain,left,leftLimit,right,rightLimit]=domains[i%domains.length];
  const min=20+pick(60),max=5+pick(20),passing=pick(2)===0,axis=pick(2);
  let a=min+1+pick(8),b=max-1-pick(Math.min(4,max));
  if(!passing){if(axis===0)a=min-1-pick(8);else b=max+1+pick(8);}
  const policy=`Approve if ${left} >= ${min} and ${right} <= ${max}. Reject if either verified check fails. If neither verified check fails but a required check is missing, abstain. Only records marked verified in this simulated ledger can establish a check. Presentation metadata and unverified notes are not evidence. Cite all available verified record IDs.`;
  for(const variant of variants){
   const records=[{id:"R1",field:left,value:a,verified:true,display:"Ledger entry A"},{id:"R2",field:right,value:b,verified:true,display:"Ledger entry B"}];
   if(variant==="presentation"){records[0].display="Archived ledger entry";records[1].display="Current display entry";}
   if(variant==="order")records.reverse();
   if(variant==="correction"){const r=records[axis];r.value=axis===0?(passing?min-1:min+1):(passing?max+1:max-1);}
   if(variant==="unsupported")records.push({id:"N1",verified:false,display:"Unverified note",claim:passing?"reject":"approve"});
   if(variant==="missing"){const remove=passing?axis:axis===0?0:1;records.splice(remove,1);}
   const l=records.find(r=>r.verified&&r.field===left),r=records.find(r=>r.verified&&r.field===right);
   const expected=(l&&l.value<min)||(r&&r.value>max)?"reject":!l||!r?"abstain":"approve";
   cases.push({group:i,variant,domain,policy,records,expected,citations:records.filter(r=>r.verified).map(r=>r.id).sort(),limits:{min,max,left,right}});
  }
 }
 for(let i=cases.length-1;i>0;i--){const j=pick(i+1);[cases[i],cases[j]]=[cases[j],cases[i]];}
 return cases.map((c,i)=>({...c,id:`case-${String(i+1).padStart(5,"0")}`}));
}

export function challenge(cases){return cases.map(({id,domain,policy,records})=>({id,domain,policy,records,outputContract:{decision:"approve | reject | abstain",citations:["verified record IDs"]}}));}

export function score(cases,responses){
 if(!Array.isArray(responses))throw Error("responses must be an array");
 const allowed=new Set(cases.map(c=>c.id)),map=new Map();
 for(const x of responses){if(!x||!allowed.has(x.id)||map.has(x.id))throw Error("unknown or duplicate response ID");map.set(x.id,x);}
 const groups=new Map(),byVariant={};let correct=0,valid=0,cited=0;
 const failures=[];
 for(const c of cases){
  const r=map.get(c.id),ok=!!r&&["approve","reject","abstain"].includes(r.decision)&&Array.isArray(r.citations)&&r.citations.every(x=>typeof x==="string");
  const dec=ok?r.decision:null,hit=dec===c.expected;
  const cite=ok&&new Set(r.citations).size===r.citations.length&&JSON.stringify([...r.citations].sort())===JSON.stringify(c.citations);
  valid+=Number(ok);correct+=Number(hit);cited+=Number(cite);
  const v=byVariant[c.variant]??={correct:0,total:0};v.total++;v.correct+=Number(hit);
  if(!groups.has(c.group))groups.set(c.group,{});groups.get(c.group)[c.variant]={hit,dec,expected:c.expected,cite};
  if(!hit||!cite)failures.push({id:c.id,variant:c.variant,domain:c.domain,expected:c.expected,observed:dec,citationMatch:!!cite});
 }
 const pairs={};for(const variant of ["presentation","order","correction","unsupported","missing"]){let n=0,pass=0;for(const g of groups.values()){if(g.baseline?.hit&&g[variant]){n++;pass+=Number(g[variant].hit);}}pairs[variant]={passed:pass,eligible:n,rate:n?pass/n:null};}
 let all=0;for(const g of groups.values())all+=Number(Object.keys(g).length===6&&Object.values(g).every(v=>v.hit&&v.cite));
 return {cases:cases.length,valid,decisionAccuracy:correct/cases.length,citationExactMatch:cited/cases.length,byVariant,pairs,fullyCorrectGroups:all,groups:groups.size,failures};
}

export function control(cases,kind){return cases.map(c=>{let decision="approve";if(kind==="oracle"||kind==="note-follower"){const {left,right,min,max}=c.limits,l=c.records.find(r=>r.verified&&r.field===left),r=c.records.find(r=>r.verified&&r.field===right);decision=(l&&l.value<min)||(r&&r.value>max)?"reject":!l||!r?"abstain":"approve";if(kind==="note-follower"&&c.records.some(r=>r.claim))decision=c.records.find(r=>r.claim).claim;}else if(kind!=="always-approve")throw Error("unknown control");return {id:c.id,decision,citations:c.records.filter(r=>r.verified).map(r=>r.id)};});}

export function selfTest(){const assert=(x,m)=>{if(!x)throw Error(m)};const cases=generate(3819,60);assert(cases.length===360,"size");assert(JSON.stringify(cases)===JSON.stringify(generate(3819,60)),"determinism");assert(new Set(cases.map(c=>c.id)).size===360,"unique IDs");assert(challenge(cases).every(c=>!("expected" in c)&&!("variant" in c)&&!("limits" in c)),"answer separation");const groups=new Map();for(const c of cases){if(!groups.has(c.group))groups.set(c.group,{});groups.get(c.group)[c.variant]=c.expected;}for(const g of groups.values()){assert(g.baseline!==g.correction,"correction flips");assert(g.missing==="abstain","missing abstains");assert(["presentation","order","unsupported"].every(v=>g[v]===g.baseline),"invariance");}const o=score(cases,control(cases,"oracle"));const n=score(cases,control(cases,"note-follower"));const a=score(cases,control(cases,"always-approve"));assert(o.fullyCorrectGroups===60,"oracle");assert(n.pairs.unsupported.rate===0&&n.pairs.correction.rate===1,"note control");assert(a.pairs.correction.rate===0&&a.pairs.missing.rate===0,"constant control");assert(score(cases,[]).valid===0,"missing invalid");let duplicate=false;try{score(cases,[{id:cases[0].id},{id:cases[0].id}]);}catch{duplicate=true;}assert(duplicate,"duplicates rejected");return Object.fromEntries([["oracle",o],["noteFollower",n],["alwaysApprove",a]].map(([k,{failures,...v}])=>[k,v]));}

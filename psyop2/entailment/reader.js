"use strict";
const get=id=>document.getElementById(id);
const study=JSON.parse(get('data').textContent);
let current;
function show(){
 const d=study.docs[Number(get('doc').value)];
 const r=study.rows.find(x=>x.id===d.id&&x.kind===get('kind').value);
 current={decision:r,evidence:d,model:study.pin};
 get('answer').textContent=r.claim;
 get('answer').className=r.output?'':'hold';
 const gold=r.gold?'supported':'unsupported';
 const verdict=r.output?(r.gold?'Accepted':'False acceptance'):(r.gold?'Missed support':'Withheld');
 get('result').textContent=verdict+' · System '+r.status+' · Review label '+gold+' · Follow-up '+r.guarded_status;
 get('note').textContent=r.note||'';
 get('model').textContent=r.scores?Object.entries(r.scores).map(([k,v])=>k+' '+v.toFixed(4)).join(' · '):'No complete score';
 get('link').href=d.url;
 get('link').textContent=d.date+' · DCPD '+d.id;
 get('quote').textContent=d.text;
 get('hash').textContent='Excerpt SHA-256 · '+d.sha256;
}
get('export').onclick=()=>{
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify(current,null,2)],{type:'application/json'}));
 a.download='claim-'+current.evidence.id+'-'+current.decision.kind+'.json';
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
const errors=study.rows.filter(r=>Boolean(r.output)!==r.gold);
if(errors.length){
 const button=document.createElement('button');
 let i=0;
 button.textContent='Inspect a mismatch ('+errors.length+')';
 button.onclick=()=>{const e=errors[i++%errors.length];get('doc').value=String(e.index);get('kind').value=e.kind;show();};
 get('shortcuts').append(button);
}
get('doc').onchange=get('kind').onchange=show;show();

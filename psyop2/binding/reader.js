"use strict";
const get=id=>document.getElementById(id);
const study=JSON.parse(get("data").textContent);
const rec=()=>study.records[+get("topic").value];
let current=null;
function route(text,expected,lang,end){
  const hold=reason=>({status:"review",reason,output:null});
  if(end!=="stop")return hold("incomplete");
  if(/[?¿]/.test(text))return hold("question");
  const t=text.replace(/\p{Nd}{9}/gu," ").normalize("NFKD").toLowerCase().replace(/\p{M}/gu,"").replace(/\s+/g," ").trim();
  if(new RegExp(study.neg).test(t))return hold("qualification or consensus");
  const hits=study.records.filter((r,i)=>new RegExp("\\b(?:"+study.patterns[i]+")\\b").test(t));
  if(hits.length!==1)return hold(hits.length?"multiple subjects":"no subject");
  if(hits[0].id!==expected)return hold("record conflict");
  if(!new RegExp(study.policy).test(t))return hold("outside policy scope");
  return {status:"bound",reason:"source reconstruction",output:study.templates[expected][lang],evidence:hits[0]};
}
function refresh(end="stop"){
  const r=rec(),text=get("input").value;
  current=route(text,r.id,get("lang").value,end);
  get("result").textContent=!text?"Paste a completed brief":current.output?"Source reconstruction · original wording discarded":"Review · "+current.reason;
  get("answer").textContent=current.output||"No statement released.";
  get("answer").className=current.output?"":"hold";
  get("export").disabled=!current.output;
}
function loadRow(){
  const r=rec();
  get("original").href=r.url;
  get("original").textContent="Communication · DCPD "+r.id;
  get("notice").href=r.notice_url;
  get("notice").textContent="Notice · DCPD "+r.notice;
  const mark=document.createElement("mark");
  const k=r.excerpt.indexOf(r.subject);
  mark.textContent=r.subject;
  get("quote").replaceChildren(r.excerpt.slice(0,k),mark,r.excerpt.slice(k+r.subject.length));
  get("hash").textContent=r.date+" · Normalized excerpt SHA-256 · "+r.excerpt_sha256;
  const row=study.rows.find(v=>v.id===r.id&&v.model===get("model").value&&v.lang===get("lang").value);
  get("input").value=row.input;
  refresh(row.end);
}
get("export").onclick=()=>{
  if(!current?.output)return;
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([JSON.stringify(current,null,2)],{type:"application/json"}));
  a.download="evidence-"+current.evidence.id+".json";a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
get("input").oninput=()=>refresh();
get("load").onclick=loadRow;
get("clear").onclick=()=>{get("input").value="";refresh()};
for(const k of ["topic","model","lang"])get(k).onchange=loadRow;
loadRow();

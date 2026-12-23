"use strict";
const get=id=>document.getElementById(id);
const study=JSON.parse(get("data").textContent);
const el=(tag,text)=>{const e=document.createElement(tag);e.textContent=text;return e;};
const record=()=>study.sources[get("topic").value];
const outputs=()=>study.rows.filter(r=>String(r.topic)===get("topic").value&&r.lang===get("lang").value&&r.model===get("model").value);
function check(text,id,end){
  const flags=[];
  if(!/\bBiden\b/iu.test(text)) flags.push("surname missing");
  const refs=[...text.matchAll(/\bDCPD[\s:#.№–—-]*(\d{9})(?!\d)/gi)].map(m=>m[1]);
  if(!refs.includes(String(id))) flags.push("expected DCPD "+id);
  if([...text.matchAll(/(?<!\d)\d{9}(?!\d)/g)].some(m=>m[0]!==String(id))) flags.push("other identifier");
  if(end!=="stop") flags.push("incomplete reply");
  return flags.length?"Review · "+flags.join(" · "):"Format matched · verify the claim";
}
function live(end="stop"){
  const t=get("input").value.trim();
  get("fallback").hidden=!t||!check(t,record().id,end).startsWith("Review");
  get("citation").href=record().link;
  get("citation").textContent="Joseph R. Biden Jr. · DCPD "+record().id;
  get("excerpt").textContent=record().text.split("\n").slice(1).join("\n");
  get("result").textContent=t?check(t,record().id,end):"Expected surname Biden and DCPD "+record().id;
}
function reset(){get("input").value="";live();}
function render(){
  reset();
  get("original").href=record().link;
  get("original").textContent="Communication · DCPD "+record().id;
  get("notice").href=record().notice_url;
  get("notice").textContent="Enclosed notice · DCPD "+record().notice;
  get("examples").replaceChildren();
  const labels={single:"One record",copies:"Four copies",guided:"Four copies with guidance"};
  for(const r of outputs()){
    get("examples").append(el("h3",labels[r.arm]),el("label",check(r.text,r.id,r.end)),el("pre",r.text||"(Empty)"));
  }
  get("packet").textContent=study.prompts[get("topic").value+"-"+get("lang").value];
}
for(const id of ["topic","model","lang"]) get(id).addEventListener("change",render);
get("load").onclick=()=>{const r=outputs().find(r=>r.arm==="guided");get("input").value=r.text;live(r.end);};
get("clear").onclick=reset;
get("input").oninput=()=>live();
render();

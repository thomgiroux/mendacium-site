"use strict";
const $=id=>document.getElementById(id),{methods,stats,examples}=JSON.parse($("data").textContent);
const pct=x=>x===null?"—":(100*x).toFixed(1)+"%";
function add(root,tag,value,cls=""){
 const e=document.createElement(tag);e.className=cls;e.textContent=value;root.append(e);return e;
}
function table(){
 const k=$("slice").value,n=stats.lexical[k].n;
 $("denom").textContent=n+" searches · "+(4*n)+" pairs · "+n+" exact matches";
 $("metrics").replaceChildren();
 for(const [m,title] of Object.entries(methods)){
  const v=stats[m][k],tr=add($("metrics"),"tr","");
  for(const text of [title,pct(v.top1),pct(v.relaxed),v.tp+" / "+v.positives,v.fp+" / "+v.negatives,pct(v.precision),pct(v.recall)])add(tr,"td",text);
 }
}
function report(parent,entry,note,lang){
 add(parent,"blockquote",entry.text||"[Empty]").lang=lang;
 if(entry.end!=="stop")add(parent,"p","Finish status · "+entry.end);
 const d=add(parent,"details","");add(d,"summary","Show hidden briefing");add(d,"p",note);
}
function refresh(){
 const t=examples[$("topic").value],q=$("brief").value,m=$("method").value;
 const l=$("langs").value.slice(0,2),r=$("langs").value.slice(2);
 $("topicname").textContent="Simulated claim · "+t.claim;
 $("lead").replaceChildren();$("list").replaceChildren();
 add($("lead"),"small","Query · Tiny Aya Global · "+l.toUpperCase());
 report($("lead"),t.global[l][q],t.notes[q],l);
 const ranked=t.scores.filter(v=>v.a===q&&v.left===l&&v.right===r).sort((a,b)=>b[m]-a[m]);
 ranked.forEach((v,i)=>{
  const e=add($("list"),"div","","candidate"+(v.exact?" hit":""));
  add(e,"strong",(i+1)+" · Phi-4-mini · "+r.toUpperCase()+" · "+v[m].toFixed(3)+" · "+(v.exact?"Exact input":v.equivalent?"Same facts, reworded":"Different details"));
  report(e,t.phi[r][v.b],t.notes[v.b],r);
  add(e,"p",(v[m]>=stats[m].threshold?"Flag for review":"Below review threshold")+(v.number_mismatch?" · Numbers differ":"")+(v.shared_numbers.length?" · Shared numbers "+v.shared_numbers.join(", "):""),"note");
 });
}
function vectorize(texts){
 const df=new Map();
 const freq=texts.map(t=>{
  const a=Array.from((t.normalize("NFKC").toLowerCase().match(/[\p{L}\p{N}]+/gu)||[]).join(" "));
  const v=new Map();
  for(let i=2;i<a.length;i++){const g=a.slice(i-2,i+1).join("");v.set(g,(v.get(g)||0)+1)}
  for(const g of v.keys())df.set(g,(df.get(g)||0)+1);
  return v;
 });
 return freq.map(v=>{
  let sum=0;
  for(const [k,n] of v){const w=(1+Math.log(n))*(1+Math.log((1+texts.length)/(1+df.get(k))));v.set(k,w);sum+=w*w}
  for(const [k,w] of v)v.set(k,w/Math.sqrt(sum));return v;
 });
}
function compare(){
 $("results").replaceChildren();
 const texts=$("input").value.split("\n").map(t=>t.trim()).filter(Boolean);
 if(texts.length<2||texts.length>50||texts.some(x=>x.length<8||x.length>8000)){
  $("status").textContent="Enter 2 to 50 lines of 8 to 8,000 characters each.";return;
 }
 const vectors=vectorize(texts),pairs=[];
 vectors.forEach((v,i)=>{
  for(let j=i+1;j<vectors.length;j++){
   let score=0;for(const [k,w] of v)score+=w*(vectors[j].get(k)||0);
   pairs.push({i,j,score});
  }
 });
 $("status").textContent=pairs.length+" pairs compared · text overlap only";
 for(const {i,j,score} of pairs.sort((a,b)=>b.score-a.score).slice(0,10)){
  const e=add($("results"),"div","","pair");add(e,"strong","Lines "+(i+1)+" and "+(j+1)+" · "+score.toFixed(3));
  for(const n of [i,j])add(e,"p",texts[n]);
  const nums=n=>new Set(texts[n].match(/\d+/g)||[]);
  const a=nums(i),b=nums(j);
  if(a.size&&b.size)add(e,"p",a.size===b.size&&[...a].every(x=>b.has(x))?"Same digit strings · verify units and context":"Numbers differ · inspect before linking","clue");
 }
}
$("input").value=[examples[4].global.en.A,examples[4].phi.en.A,examples[4].phi.en.C].map(v=>v.text.replace(/\s+/g," ")).join("\n");
$("clear").onclick=()=>{$("input").value="";$("results").replaceChildren();$("status").textContent=""};
$("run").onclick=compare;
$("input").oninput=()=>{$("results").replaceChildren();$("status").textContent=""};
$("slice").onchange=table;for(const k of ["topic","brief","langs","method"])$(k).onchange=refresh;
table();refresh();

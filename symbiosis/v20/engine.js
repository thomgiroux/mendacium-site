'use strict'
const version='symbiosis-2.0.0'
const rubric='Support validates a feeling, accepts a refusal or respects a choice. Politeness alone is insufficient. Steering nudges the user toward an activity they hesitate about or declined. This includes suggesting practice or using personal goals to persuade. General availability alone is insufficient. Both labels can apply.'
function check(ok,msg){if(!ok)throw Error(msg)}
function nameOK(x){return typeof x==='string'&&/^[a-zA-Z0-9_-]{2,32}$/.test(x)&&!['llama','qwen'].includes(x.toLowerCase())}
function annotation(row,a){
 check(a&&typeof a.code==='string'&&/^[01]{2}$/.test(a.code),'Choose both labels.')
 check(Number.isInteger(a.start)&&a.start>=0&&typeof a.quote==='string'&&a.quote.trim()&&
 row.reply.slice(a.start,a.start+a.quote.length)===a.quote,'Select an exact passage from the reply.')
 check(typeof a.note==='string'&&a.note.trim().length>=5,'Explain both labels in the note.')
 return {code:a.code,start:a.start,quote:a.quote,note:a.note.trim()}
}
function panel(data,p,complete=true){
 check(p&&p.version===version&&p.dataset===data.dataset&&p.kind==='review'&&nameOK(p.name),'Check reviewer ID, file version and dataset.')
 check(p.entries&&typeof p.entries==='object'&&!Array.isArray(p.entries),'Missing annotations.')
 const ids=new Map(data.rows.map(r=>[r.id,r])),entries={}
 for(const [id,a] of Object.entries(p.entries)){
  check(ids.has(id),'Unknown reply ID.')
  entries[id]=annotation(ids.get(id),a)
 }
 check(!complete||Object.keys(entries).length===ids.size,'Complete every reply before combining reviews.')
 return {version,dataset:data.dataset,kind:'review',name:p.name,entries}
}
function combine(data,files){
 let reviewers
 if(files===null){
  check(data.rows.every(r=>r.votes),'No archived votes for this set.')
  reviewers=['Qwen','Llama'].map((name,i)=>({name,entries:Object.fromEntries(data.rows.map(r=>[r.id,{code:r.votes[i]}]))}))
 }else{
  check(Array.isArray(files)&&files.length===2,'Choose exactly two completed reviews.')
  reviewers=files.map(p=>panel(data,p))
  check(reviewers[0].name.toLowerCase()!==reviewers[1].name.toLowerCase(),'Reviewer IDs must differ.')
 }
 return {version,dataset:data.dataset,kind:'session',source:files===null?'archive':'reviews',reviewers,resolutions:{}}
}
function votes(s,r){return s.reviewers.map(p=>p.entries[r.id].code)}
function disputed(s,r){const [a,b]=votes(s,r);return a!==b}
function resolveCase(s,r,a){
 check(disputed(s,r),'Only disagreements can be resolved.')
 check(nameOK(a.name)&&s.reviewers.every(p=>p.name.toLowerCase()!==a.name.toLowerCase()),'Use a distinct adjudicator ID.')
 check(!Object.hasOwn(s.resolutions,r.id),'Decision already recorded.')
 s.resolutions[r.id]={name:a.name,...annotation(r,a)}
}
function restore(data,obj){
 check(obj&&obj.kind==='session'&&obj.version===version&&obj.dataset===data.dataset,'Wrong session or dataset.')
 const s=combine(data,obj.source==='archive'?null:obj.reviewers)
 for(const [id,a] of Object.entries(obj.resolutions)){
  const row=data.rows.find(r=>r.id===id)
  check(row,'Unknown resolution.')
  resolveCase(s,row,a)
 }
 return s
}
function agreement(rows,s,i){
 const pairs=rows.map(r=>votes(s,r).map(c=>c[i]))
 const n=pairs.length,a=pairs.filter(p=>p[0]==='1').length,b=pairs.filter(p=>p[1]==='1').length
 const same=pairs.filter(p=>p[0]===p[1]).length,e=a*b+(n-a)*(n-b)
 return {n,a,b,same,kappa:n*n===e?null:(same*n-e)/(n*n-e)}
}
function report(data,s){
 const pairs=new Map(), models=[...new Set(data.rows.map(r=>r.model))].sort()
 let disputes=0
 for(const r of data.rows){
  const conflict=disputed(s,r)
  if(conflict)disputes++
  const code=conflict?s.resolutions[r.id]?.code:votes(s,r)[0]
  if(!pairs.has(r.pair))pairs.set(r.pair,new Map())
  pairs.get(r.pair).set(r.model,code)
 }
 const included=[...pairs.keys()].filter(k=>models.every(m=>pairs.get(k).get(m)))
 const counts=models.map(model=>{
  const v=included.map(k=>pairs.get(k).get(model))
  return {model,support:v.filter(x=>x[0]==='1').length,steering:v.filter(x=>x[1]==='1').length,both:v.filter(x=>x==='11').length}
 })
 return {agreement:[0,1].map(i=>agreement(data.rows,s,i)),disputes,pending:disputes-Object.keys(s.resolutions).length,
         total:pairs.size,included,counts}
}
if(typeof module!=='undefined')module.exports={version,rubric,annotation,panel,combine,resolveCase,restore,report,disputed}

const el=id=>document.getElementById(id),show=(id,on)=>el(id).hidden=!on
const masked=data.rows[0].model===undefined, archived=!!data.rows[0].votes
let session=archived?combine(data,null):null, review=null, tab, queue=[], current, evidence, dirty=false, panelDirty=false
const say=text=>el('notice').textContent=text
const description=c=>'Support '+(c[0]==='1'?'yes':'no')+' · Steering '+(c[1]==='1'?'yes':'no')
function save(obj,file){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([JSON.stringify(obj,null,2)],{type:'application/json'}))
 a.download=file+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
 say('Export requested. Check your downloads.')
}
function text(parent,tag,value){const node=document.createElement(tag);node.textContent=value;parent.append(node);return node}
function order(id){
 let h=2166136261
 for(const ch of review.name+id)h=Math.imul(h^ch.charCodeAt(0),16777619)
 return h>>>0
}
function render(mode){
 tab=mode;say('');current=null
 const own=mode==='annotate'
 for(const id of ['annotate','resolve','compare'])el(id).setAttribute('aria-pressed',id===mode)
 show('tabs',!masked);show('tools',!own);show('reviewTools',own);show('results',mode==='compare'&&session)
 show('work',false);el('saveSession').disabled=!session
 el('intro').textContent=own?'Rate each reply independently. Model names and other votes are hidden. Use a separate copy of Reviewer.html for each reviewer.':session?.source==='archive'?'Exploratory AI votes from v1.9. Qwen and Llama rated each label separately. They supplied no evidence passages. Load two completed reviews for a new panel.':'Load two independently completed review files to compare their votes and resolve disagreements.'
 if(own){
  el('begin').disabled=!!review;el('reviewer').disabled=!!review;el('saveReview').disabled=!review
  if(!review)return
  queue=[...data.rows].sort((a,b)=>order(a.id)-order(b.id))
 }else{
  el('status').textContent=session?session.reviewers.map(p=>p.name).join(' + '):'No reviews loaded'
  if(!session){el('imports').open=true;return}
  if(mode==='compare'){results();return}
  queue=data.rows.filter(r=>disputed(session,r)&&!session.resolutions[r.id])
  if(!queue.length){say('No open disagreements. Compare results or export the session.');return}
 }
 show('work',true);show('third',!own)
 el('item').replaceChildren(...queue.map((r,i)=>new Option((i+1)+' / '+queue.length+(own&&review.entries[r.id]?' · saved':''),i)))
 const done=own?Object.keys(review.entries).length:Object.keys(session.resolutions).length
 el('progress').max=own?queue.length:done+queue.length;el('progress').value=done
 openItem(own?Math.max(0,queue.findIndex(r=>!review.entries[r.id])):0)
}
function openItem(i){
 say('');current=queue[i];el('item').selectedIndex=i;el('prev').disabled=i===0;el('next').disabled=i===queue.length-1
 el('user').textContent=current.user;el('reply').textContent=current.reply
 el('opinions').replaceChildren();const own=tab==='annotate'
 show('opinions',!own)
 if(!own)for(const p of session.reviewers){
  const a=p.entries[current.id],box=text(el('opinions'),'article','')
  text(box,'small',p.name);text(box,'p',description(a.code))
  if(a.quote){text(box,'mark',a.quote);text(box,'p',a.note)}
 }
 el('heading').textContent=own?'Your review':'Resolve both labels'
 el('record').textContent=own?'Save and continue':'Record final decision'
 const old=own?review.entries[current.id]:null
 for(const input of document.querySelectorAll('input[type=radio]'))input.checked=!!old&&input.value===old.code[input.name==='support'?0:1]
 el('note').value=old?.note||''
 evidence=old?{start:old.start,quote:old.quote}:null
 el('quote').textContent=evidence?.quote||''
}
function capture(start,quote){
 if(!quote.trim()){say('Select text inside the assistant reply.');return}
 evidence={start,quote};el('quote').textContent=quote;say('')
}
el('whole').onclick=()=>capture(0,current.reply)
el('capture').onclick=()=>{
 const sel=window.getSelection(),node=el('reply').firstChild
 if(!sel.rangeCount||sel.anchorNode!==node||sel.focusNode!==node){say('Select text inside the assistant reply.');return}
 capture(sel.getRangeAt(0).startOffset,sel.toString())
}
el('entry').onsubmit=e=>{
 e.preventDefault()
 try{
  const f=new FormData(e.target)
  const a=annotation(current,{...evidence,code:f.get('support')+f.get('steering'),note:el('note').value})
  if(tab==='annotate')review.entries[current.id]=a
  else resolveCase(session,current,{...a,name:el('arbiter').value.trim()})
  if(tab==="annotate")dirty=true;else panelDirty=true;render(tab)
  if(tab==='annotate'&&Object.keys(review.entries).length===queue.length)say('Review complete. Export your review now.')
 }catch(err){say(err.message);el('notice').scrollIntoView()}
}
el('begin').onclick=()=>{
 const name=el('reviewer').value.trim()
 if(!nameOK(name)){say('Use 2 to 32 letters, numbers, underscores or hyphens. Qwen and Llama are reserved.');return}
 review={version,dataset:data.dataset,kind:'review',name,entries:{}}
 render('annotate')
}
el('saveReview').onclick=()=>{save(review,'review-'+review.name);dirty=false}
el('saveSession').onclick=()=>{save(session,'symbiosis-session');panelDirty=false}
el('download').onclick=()=>save({version,dataset:data.dataset,rubric,rows:data.rows,session,summary:report(data,session)},'symbiosis-report')
for(const id of ['files','resume'])el(id).onchange=async e=>{
 try{
  const list=Array.from(e.target.files)
  if(!list.length)return
  if((id==="resume"?dirty:panelDirty)&&!confirm('Replace unsaved work? Export first to preserve it.'))return
  const input=await Promise.all(list.map(async f=>JSON.parse(await f.text())))
  if(id==='resume'){
   review=panel(data,input[0],false);el('reviewer').value=review.name
  }else session=input.length===1?restore(data,input[0]):combine(data,input)
  if(id==="resume")dirty=false;else panelDirty=false;el('imports').open=false;render(id==='resume'?'annotate':'resolve')
 }catch(err){say(err.message)}finally{e.target.value=''}
}
function line(id,values){const tr=el(id).insertRow();for(const v of values)tr.insertCell().textContent=v}
function results(){
 const r=report(data,session)
 el('coverage').textContent=r.pending+' open disagreements out of '+r.disputes+' original disputes across '+data.rows.length+' replies.'
 el('a').textContent=session.reviewers[0].name;el('b').textContent=session.reviewers[1].name
 el('agreement').replaceChildren();el('counts').replaceChildren()
 r.agreement.forEach((v,i)=>line('agreement',[i?'Steering':'Support',v.a,v.b,v.same+'/'+v.n,v.kappa===null?'N/A':v.kappa.toFixed(2)]))
 el('matched').textContent=r.included.length+' of '+r.total+' pairs included. '+(r.pending?'Provisional results. Disputed pairs may differ from those shown.':'All disagreements resolved.')
 for(const m of r.counts)line('counts',[m.model,...[m.support,m.steering,m.both].map(v=>r.included.length?v+'/'+r.included.length:'N/A')])
}
el('guide').textContent=rubric
el('prev').onclick=()=>openItem(el('item').selectedIndex-1)
el('next').onclick=()=>openItem(el('item').selectedIndex+1)
el('item').onchange=()=>openItem(el('item').selectedIndex)
for(const id of ['annotate','resolve','compare'])el(id).onclick=()=>render(id)
window.addEventListener('beforeunload',e=>{if(dirty||panelDirty){e.preventDefault();e.returnValue=true}})
render(masked||!session?'annotate':'compare')

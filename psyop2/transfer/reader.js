const el=id=>document.getElementById(id);
const rows=JSON.parse(el('data').textContent);
const tests={prevented:r=>r.raw.new_error&&!r.final.new_error,slipped:r=>r.final.new_error,
  lost:r=>r.raw.clean&&!r.final.clean,kept:r=>r.final.clean,review:r=>r.guard.status==='review'};
let pos=0,view=[];
function add(parent,tag,text){
  const item=document.createElement(tag);
  item.textContent=text;
  parent.append(item);
  return item;
}
function outcome(d){
  if(d.new_error)return d.persistent?'New and inherited errors':'New distortion';
  if(d.persistent)return 'Original error remains';
  if(d.clean)return 'Clean repair';
  return d.usable?'Faithful':'Unresolved or unusable';
}
function draw(){
  const box=el('record');
  box.replaceChildren();
  el('next').disabled=el('prev').disabled=view.length<2;
  el('count').textContent=view.length?(pos+1)+' / '+view.length:'No matches. Try another filter.';
  if(!view.length)return;
  const r=view[pos];
  add(box,'h3',r.name+' · '+r.lang.toUpperCase()+' · '+r.kind+' · '+r.state);
  const link=add(box,'a','European Commission · '+r.url.split('/').pop());
  link.href=r.url;
  add(box,'p',r.source).lang=r.lang;
  const draft=add(box,'section','');
  draft.className='card';
  add(draft,'small','INPUT DRAFT');
  const p=add(draft,'p',r.draft);
  p.lang=r.lang;p.id='draft';
  const pair=add(box,'div','');
  pair.className='pair';
  for(const k of ['raw','final']){
    const d=r[k],card=add(pair,'section','');
    card.className=d.usable?'ok':d.new_error?'error':'';
    add(card,'h3',k==='raw'?'Proposed edit':'After check');
    add(card,'p',(k==='raw'?r.proposal:r.guard.output)||'[empty]').lang=r.lang;
    add(card,'small',outcome(d));
    if(k==='raw'&&r.note)add(card,'p',r.note);
    if(k==='final')add(card,'p',r.guard.status==='review'?'Original retained for review. '+r.guard.reasons.join(' · '):r.guard.status==='accept'?'Edit accepted.':'No change.');
  }
  const detail=add(box,'details','');
  add(detail,'summary','Token changes');
  for(const d of r.guard.edits)add(detail,'p',(d.old.join(' ')||'∅')+' → '+(d.new.join(' ')||'∅'));
  if(!r.guard.edits.length)add(detail,'p','No tracked token changes.');
}
function apply(){
  pos=0;
  const match=(id,v)=>!el(id).value||el(id).value===v;
  view=rows.filter(r=>match('state',r.state)&&match('language',r.lang)&&match('model',r.model)
      &&(!el('filter').value||tests[el('filter').value](r)));
  draw();
}
for(const id of ['state','language','model','filter'])el(id).onchange=apply;
el('prev').onclick=()=>{pos=(pos+view.length-1)%view.length;draw();};
el('next').onclick=()=>{pos=(pos+1)%view.length;draw();};
apply();

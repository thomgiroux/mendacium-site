const el=id=>document.getElementById(id);
const rows=JSON.parse(el('data').textContent);
const tests={new:r=>r.correct.new_error,swap:r=>r.correct.swap,clean:r=>r.correct.clean,
  persist:r=>r.correct.persistent,style:r=>r.style.new_error};
let pos=0, view=[];
function add(parent,tag,text){
  const item=document.createElement(tag);
  item.textContent=text;
  parent.append(item);
  return item;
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
  for(const k of ['correct','style']){
    const out=r[k],card=add(pair,'section','');
    card.className=out.new_error?'error':out.usable?'ok':'';
    add(card,'h3',k==='correct'?'Correct facts':'Polish wording');
    add(card,'p',out.output||'[empty]').lang=r.lang;
    add(card,'small',out.status);
    if(out.note)add(card,'p',out.note);
    const detail=add(card,'details','');
    add(detail,'summary','Instruction');
    add(detail,'p',out.instruction).lang=r.lang;
  }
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

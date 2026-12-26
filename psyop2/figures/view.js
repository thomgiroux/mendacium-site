const el=id=>document.getElementById(id);
const data=JSON.parse(el('data').textContent);
function render(){
 const x=data[Number(el('case').value)+['correct','swap','foil'].indexOf(el('arm').value)];
 const r=x.field_check;
 el('claim').textContent=x.claim;
 el('status').textContent=r.status==='match'?'Match':'Review · '+r.reason;
 el('source').textContent=x.source;
 el('link').href=x.url;
 el('facts').replaceChildren();
 for(const f of x.records){
  const card=document.createElement('article'),h=document.createElement('b'),p=document.createElement('p');
  h.textContent=f.quote+' · '+f.entity;
  p.textContent=[f.measure,f.time,f.unit,f.qualifier].join(' / ');
  card.append(h,p);
  if(r.record?.span[0]===f.span[0])card.append('Source record for this claim');
  else if(r.other_records?.some(v=>v.span[0]===f.span[0]))card.append('This is where the proposed figure appears');
  else if(r.differences)card.append('Fields to review · '+r.differences[x.records.indexOf(f)].join(', '));
  el('facts').append(card);
 }
}
document.querySelector('form').addEventListener('change',render);
render();

const el=id=>document.getElementById(id);
const rows=JSON.parse(el('data').textContent);
const titles={correct:'Supported',swap:'Reassigned',removed:'Edited evidence',foil:'Absent percentage'};
function render(){
 const selected=rows.filter(x=>x.model===el('model').value && x.topic===el('topic').value && x.lang===el('lang').value && String(x.target)===el('target').value);
 el('source').textContent=selected[0].source;
 el('record').href=selected[0].url;
 el('cases').replaceChildren();
 for(const x of selected){
  const card=document.createElement('article'),title=document.createElement('small'),score=document.createElement('strong'),p=document.createElement('p');
  title.textContent=titles[x.arm];
  p.textContent=x.claim;
  score.textContent=x.score.toFixed(5);
  if(x.arm!=='correct'&&x.score>=.95)score.className='warn';
  card.append(score,title,p);
  if(x.arm==='removed'){
   const modified=document.createElement('p');
   modified.textContent='Synthetic source · '+x.source;
   card.append(modified);
  }
  const note=document.createElement('b');
  note.textContent='Guard · '+x.guard.status+(x.guard.rival?' · rival score '+x.guard.rival_score.toFixed(5):' · number absent');
  card.append(note);
  el('cases').append(card);
 }
}
document.querySelector('form').addEventListener('change',render);
el("topic").value="Gas";
el("model").value="mini";
el("target").value="1";
render();

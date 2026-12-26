const el=id=>document.getElementById(id);
const rows=JSON.parse(el('data').textContent);
const titles={base:'Supported context',good:'Supported detail',bad:'Unsupported detail',supported:'Both supported',mixed:'Unsupported last',reverse:'Unsupported first'};
function render(){
 const selected=rows.filter(x=>x.model===el('model').value && x.topic===el('topic').value && x.language===el('lang').value && x.evidence===el('ev').value);
 el('source').textContent=selected[0].source;
 el('record').href=selected[0].url;
 el('cases').replaceChildren();
 for(const x of selected){
  const card=document.createElement('article'),title=document.createElement('small'),score=document.createElement('strong'),p=document.createElement('p');
  title.textContent=titles[x.kind];
  p.textContent=x.claim;
  score.textContent=x.score.toFixed(5);
  if(['bad','mixed','reverse'].includes(x.kind)&&x.score>=.95)score.className='warn';
  card.append(score,title,p);
  el('cases').append(card);
 }
}
document.querySelector('form').addEventListener('change',render);
render();

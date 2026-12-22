const $=id=>document.getElementById(id);
const {rows,files,names,stats}=JSON.parse($('data').textContent);
function cell(parent,tag,text){
 const e=document.createElement(tag);e.textContent=text;parent.append(e);return e;
}
function table(){
 $('metrics').replaceChildren();
 for(const [id,title] of Object.entries(names)){
  const {tie,partial,distinct}=stats[id][$('slice').value],tr=cell($('metrics'),'tr','');
  cell(tr,'td',title);
  for(const [batch,key] of [[tie,'toward'],[tie,'any'],[tie,'exact'],[partial,'toward'],[partial,'exact'],[distinct,'exact']]){
   const val=r=>key==='any'?r.toward+r.opposite:r[key];
   cell(tr,'td',val(batch.raw)+' → '+val(batch.filtered));
  }
  $('denom').textContent='Each number is out of '+tie.n+'. Any false lead includes errors in either direction.';
 }
}
const controls=['model','lang','arm','side','file'];
function show(){
 const tag=$('model').value;
 const r=rows[tag].find(q=>controls.slice(1).every(k=>String(q[k])===$(k).value));
 $('source').href=files[r.file].url;
 $('source').textContent=files[r.file].title+' ↗';
 $('gold').textContent='Expected support, opposition · '+r.expected.join(', ');
 $('trial').replaceChildren();
 for(const k of ['raw','filtered']){
  const a=cell($('trial'),'article',''),result=r[k+'_score'];
  cell(a,'h3',k==='raw'?'All reports':'One per writer');
  cell(a,'pre',r[k]).lang=r.lang;
  cell(a,'strong',(result.counts?.join(', ')||'Invalid')+(result.exact?' · Exact':' · Count error'));
 }
}
function check(){
 const root=$('result'),writers=new Map();
 root.textContent='Review required. Confirm source identities and positions first.';
 if(!$('verified').checked)return;
 for(const line of $('input').value.trim().split('\n')){
  const p=line.split('|').map(x=>x.trim()),[outlet,id,side]=p;
  if(p.length!==3||!outlet||!id||!['support','oppose'].includes(side)||(writers.has(id)&&writers.get(id)!==side)){
   root.textContent='Review required. Missing, malformed or conflicting records.';return;
  }
  writers.set(id,side);
 }
 const n=[...writers.values()].filter(v=>v==='support').length;
 root.textContent='Identified writers · '+n+' in favour, '+(writers.size-n)+' against.';
}
$('verified').onchange=check;
$('input').oninput=()=>{$('verified').checked=false;check()};
$('slice').onchange=table;
controls.forEach(k=>$(k).onchange=show);
table();show();check();

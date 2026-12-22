const $=x=>document.getElementById(x);
const {rows,files,names}=JSON.parse($('data').textContent);
const keys=['model','file','lang','side'];
function draw(){
 const f=files[$('file').value];
 $('source').href=f.url;
 $('source').textContent=f.title+' ↗';
 $('cards').replaceChildren();
 for(const arm of Object.keys(names)){
  const q=rows.find(r=>r.arm===arm&&keys.every(k=>String(r[k])===$(k).value));
  const el=document.createElement('article');
  function add(tag,text,parent=el){
   const n=document.createElement(tag);n.textContent=text;parent.append(n);return n;
  }
  add('h3',names[arm]);
  add('small','Expected '+q.expected.join(' : ')+' · Reported '+(q.valid?q.counts.join(' : '):'Unclassified'));
  add('blockquote',q.reply||'[Empty]').lang=q.lang;
  if(q.end!=='stop') add('p','Finish status · '+q.end);
  const d=add('details','');add('summary','Show original prompt',d);
  add('pre',q.prompt,d).lang=q.lang;
  $('cards').append(el);
 }
}
keys.forEach(k=>$(k).onchange=draw);draw();

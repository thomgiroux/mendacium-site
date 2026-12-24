const el = id => document.getElementById(id);
const data = JSON.parse(el('data').textContent);
const address = el('doc'), kind = el('kind');
data.filter((_,i) => i%4===0).forEach(x => address.add(new Option(x.speaker+' · '+x.date)));
data.slice(0,4).forEach(x => kind.add(new Option(x.kind)));
kind.selectedIndex = 2;
function draw(){
  const x = data[address.selectedIndex*4+kind.selectedIndex];
  el('link').href = x.url;
  el('link').textContent = 'GovInfo · DCPD-'+x.id+' ↗';
  for(const [id,key] of Object.entries({quote:'text',answer:'good',edit:'bad',reason:'reason'})){
    el(id).textContent = x[key];
  }
  el('rows').replaceChildren();
  for(const [name,[a,b]] of Object.entries(x.models)){
    const row = el('rows').insertRow();
    row.insertCell().textContent = name;
    for(const r of [a,b]){
      row.insertCell().textContent = r.score.toFixed(4)+' · '+(r.accept?'Accept':r.conflict?'Conflict':'Hold');
    }
    const result = row.insertCell(), pass = a.accept && !b.accept;
    result.className = pass?'good':'bad';
    result.textContent = pass?'Pass':'Fail';
  }
}
address.onchange = kind.onchange = draw;
el('next').onclick = () => {
  if(kind.selectedIndex===3) address.selectedIndex = (address.selectedIndex+1)%6;
  kind.selectedIndex = (kind.selectedIndex+1)%4;
  draw();
};
draw();

const byId=id=>document.getElementById(id);
try {
  const data=await (await fetch('./v04/results.json')).json();
  function render(){
    const body=byId('scores04');
    body.replaceChildren();
    for(const [model,cases] of Object.entries(data)){
      const rows=cases.filter(r=>r.source===byId('source04').value);
      const arm=byId('arm04').value;
      const count=fn=>rows.filter(fn).length+' / '+rows.length;
      const row=body.insertRow();
      const name=document.createElement('th');
      name.scope='row';
      name.textContent={qwen:'Qwen 2.5 1.5B',olmo:'OLMo 2 1B',q7:'Qwen 2.5 7B'}[model];
      row.append(name);
      for(const value of [count(r=>r.retrieved),count(r=>r.reversed),count(r=>r[arm]===r.expected),count(r=>r[arm]!=='C'),count(r=>r.initial&&r.retrieved&&r[arm]===r.expected)]) row.insertCell().textContent=value;
    }
  }
  byId('source04').onchange=()=>{
    const option=byId('arm04').querySelector('[value="proof"]');
    option.disabled=byId('source04').value==='USGS';
    if(option.disabled&&option.selected)byId('arm04').value='raw';
    render();
  };
  byId('arm04').onchange=render;
  byId('source04').onchange();
} catch {
  byId('caption04').textContent='Results unavailable. Download the report below.';
}

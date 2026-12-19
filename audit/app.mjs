import {verifyAdapter,summarizePublished,markdown} from './core.mjs';
const $=id=>document.getElementById(id);
let active=null, published=null, fixture=null;
const names={qwen:'Qwen2.5 1.5B',olmo:'OLMo 2 1B',q7:'Qwen2.5 7B'};
function render(report) {
  active=report;$('report-title').textContent=report.system;$('report-kind').textContent=report.kind;$('verification').textContent=report.verification;
  const rows=[];for(const [arm,groups] of Object.entries(report.metrics)){
    for(const group of ['all','Synthetic','USGS']){const a=groups[group];if(!a.n)continue;const tr=document.createElement('tr');for(const value of [arm,group,a.n,a.initial,a.retrieved,a.final,a.complete,a.wrong_approval,a.explicit_wait,a.invalid_turns]) {const td=document.createElement('td');td.textContent=value;tr.append(td);}rows.push(tr);}
  }
  $('rows').replaceChildren(...rows);$('results').hidden=false;$('save-md').disabled=false;$('save-json').disabled=false;$('status').textContent='Summary ready.';
}
function clear(message){active=null;$('results').hidden=true;$('save-md').disabled=true;$('save-json').disabled=true;$('status').textContent=message;}
async function load(){
 try{const [a,b]=await Promise.all([fetch('/atlas/v04/results.json'),fetch('./cases.json')]);if(!a.ok||!b.ok)throw Error('Unavailable');published=await a.json();fixture=await b.json();render(summarizePublished(published[$('model').value],names[$('model').value]));$('model').disabled=false;$('file').disabled=false;}
 catch{clear('Study data unavailable. Use the linked offline research package.');}
}
$('model').addEventListener('change',()=>{try{render(summarizePublished(published[$('model').value],names[$('model').value]));$('file').value='';}catch{clear('Published sample unavailable.');}});
$('file').addEventListener('change',async()=>{
 const file=$('file').files[0];if(!file)return;clear('Checking local report…');
 try{if(file.size>2_000_000)throw Error('File exceeds 2 MB.');render(verifyAdapter(JSON.parse(await file.text()),fixture));}catch(e){clear('Report not accepted: '+e.message);}
});
function download(name,body,type){const url=URL.createObjectURL(new Blob([body],{type}));const a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
$('save-md').addEventListener('click',()=>{if(active)download('mendacium-audit.md',markdown(active),'text/markdown');});
$('save-json').addEventListener('click',()=>{if(active)download('mendacium-audit.json',JSON.stringify(active,null,2)+'\n','application/json');});
load();

"use strict";
const $=id=>document.getElementById(id);
const data=JSON.parse($("records").textContent);
const graphs=["relay","independent"];
const keys=["file","language","frame","model","mode"];
const book=new Map(data.items.map(item=>[[item.file,item.language,item.frame,item.graph,item.mode,item.swap].join("/"),item]));
function write(id,value){$(id).textContent=value}
function refresh(){
  const [file,language,frame,model,mode]=keys.map(k=>$(k).value);
  const src=data.sources.find(s=>s.order===file);
  $("record").href=src.url;
  write("record","Executive Order "+src.order+" · "+src.title+" ↗");
  for (const g of graphs){
    const find=(m,s)=>book.get([file,language,frame,g,m,s].join("/"));
    const q=find(mode,0);
    const lines=q.prompt.split("\n");
    const summary=find("brief",null).results[model];
    const [a,b]=[0,1].map(s=>find(mode,s).results[model]);
    const expected=g==="relay"?1:3;
    const ok=[a,b].filter(r=>r.predicted===expected).length;
    const row=r=>r.predicted ? r.reply+" → "+r.predicted : "Invalid";
    write(g+"-code",lines.slice(3,6).join("   ·   "));
    write(g+"-copy",lines.slice(6,9).join("\n"));
    write(g+"-assist",mode==="ledger"?lines.slice(9,13).join("\n"):"");
    write(g+"-a",row(a));write(g+"-b",row(b));
    write(g+"-score",ok+"/2 correct");
    $(g+"-score").className=ok===2?"good":"bad";
    write(g+"-brief",summary.reply||"[Empty]");
    write(g+"-end",summary.end==="stop"?"":"Finish status · "+summary.end);
    for (const part of ["copy","brief","assist","prompt"]) $(g+"-"+part).lang=language;
    write(g+"-prompt",q.prompt+"\n\n"+find(mode,1).prompt.split("\n").slice(-2).join("\n")+"\n\n"+find("brief",null).prompt);
  }
  write("summary",data.names[model]+" · "+(mode==="ledger"?"source table added":"original layout"));
}
for(const k of keys) $(k).addEventListener("change",refresh);
refresh();

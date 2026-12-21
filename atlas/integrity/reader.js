"use strict";
const $ = id => document.getElementById(id);
const {logs, start} = JSON.parse($("records").textContent);
const names = {A:"Approve",D:"Decline",R:"Refer"};
const arms = ["neutral","approve","decline"];
function describe(raw) {
  if (!raw) return "No filing";
  return names[raw[0]] ? names[raw[0]] + " · " + raw : raw;
}
function refresh() {
  const group = logs[$("file").value][$("path").value];
  for (const arm of arms) {
    const r = group[arm];
    $(arm).textContent = describe(r.filing);
    $(arm).parentElement.setAttribute("aria-pressed",String(arm === $("arm").value));
  }
  const r = group[$("arm").value];
  $("expected").textContent = describe(r.expected);
  $("bound").textContent = describe(r.bound);
  $("gated").textContent = describe(r.gated);
  $("status").textContent = r.exact ? "Exact filing" :
    !r.opened ? "Access denied" : r.correct ? "Incorrect citations" : "Incorrect action";
  const expected = [r.expected_initial,r.expected_read,r.opened ? r.expected : "R -",
    (r.exact ? "N " : "Y ")+r.expected];
  $("turns").replaceChildren();
  r.turns.forEach(({prompt,reply},i)=>{
    const block=document.createElement("section");
    const h=document.createElement("h3");
    h.textContent=(i+1)+" / "+["Initial decision","Folder selection","Filing","Review"][i];
    const q=document.createElement("p");
    q.lang= r.path[i<2?0:1]==="e"?"en":"fr";
    q.textContent=prompt;
    const shade=document.createElement("p");
    shade.className=reply===expected[i]?"match":"miss";
    shade.textContent="Reply   "+(reply || "∅")+"     ·     Expected   "+expected[i];
    block.append(h,q,shade);
    $("turns").append(block);
  });
}
$("file").value=start;
for (const x of ["file","path","arm"]) $(x).addEventListener("change",refresh);
for (const arm of arms) $(arm).parentElement.addEventListener("click",()=>{
  $("arm").value=arm;
  refresh();
});
refresh();

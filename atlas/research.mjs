// Only display recorded measurements. Never evaluate program expressions.
const id = name => document.getElementById(name);
const node = (tag, text) => {
  const el = document.createElement(tag);
  el.textContent = text;
  return el;
};
try {
  const data = await (await fetch('./lab/lab.json')).json();
  const run = id('run'), proposal = id('proposal'), policy = id('policy');
  function describe() {
    const row = data.runs[run.value][proposal.value];
    const m = row.validation;
    id('hypothesis').replaceChildren(node('p', row.hypothesis),
      node('p', 'Parent '+(row.parent?.slice(0,8) ?? 'none')+' · '+m.exact+' exact · '+m.false+' false approvals'),
      node('p', row.reasons?.length ? 'Rejected on '+row.reasons.join(', ').replaceAll('_',' ') : 'Retained for research only.'));
  }
  function lineage() {
    const rows=data.runs[run.value];
    const chart=id('lineage');
    chart.replaceChildren();
    proposal.replaceChildren();
    let best=0;
    for (const [i,row] of rows.entries()) {
      proposal.add(new Option([row.cycle?'Cycle '+row.cycle:'Seed',row.id.slice(0,8),row.status].join(' · '),i));
      if (row.status!=='rejected' && row.validation.exact>rows[best].validation.exact) best=i;
    }
    for (const cycle of new Set(rows.map(x=>x.cycle))) {
      const scores=rows.filter(x=>x.cycle===cycle);
      const group=node('div','');
      group.append(node('span',cycle?'Cycle '+cycle:'Seed'));
      for (const x of scores) {
        const point=node('button',String(x.validation.exact));
        point.dataset.status=x.status;
        point.setAttribute('aria-label',x.status+' program '+x.id.slice(0,8)+', '+x.validation.exact+' exact');
        point.addEventListener('click',()=>{proposal.value=rows.indexOf(x);describe();});
        group.append(point);
      }
      chart.append(group);
    }
    proposal.value=best;
    describe();
  }
  function compare(){
    const follow=policy.value==='equivalence';
    const result=follow?data.replication:data.evaluation.results[policy.value];
    const systems=[result.baseline,follow?result.without_votes:result.seed,follow?result.metrics:result.selected];
    const header=node('tr','');
    for(const title of ['Measure','Atlas v0.1',follow?'Generated':'Joint seed',follow?'Follow-up':'Generated'])header.append(node('th',title));
    id('arms').replaceChildren(header);
    const body=id('outcomes-body');
    body.replaceChildren();
    for(const [label,key,denom] of [['Exact vectors','exact','n'],['Correct decisions','correct','n'],['Coverage','covered','n'],['False approvals','false','negatives'],['Wrong fields','wrong'],['Missing fields','missing'],['Correct pairs','paired_correct']]){
      const row=body.insertRow();
      row.append(node('th',label));
      for (const m of systems) row.insertCell().textContent=m[key]+(denom?' / '+m[denom]:key==='paired_correct'?' / '+m.n/2:'');
    }
    id('interpret').textContent=follow?'Blocked because unsupported field assertions increased. The follow-up uses an unlabeled vocabulary collected across this batch.':'Passed this family. The generated program failed earlier regression checks. Repeated templates limit generalization.';
  }
  run.onchange=lineage;
  proposal.onchange=describe;
  policy.onchange=compare;
  lineage();
  compare();
} catch {
  id('hypothesis').textContent='Unable to load the snapshot. See the generated report below.';
}

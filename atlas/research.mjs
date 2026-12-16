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
    const reasons = {
      'no train gain': 'no improvement on practice examples',
      'no validation gain': 'no improvement on the next examples',
      false: 'more wrong approvals', conflict_unknown: 'missed disagreements',
      correct: 'fewer correct decisions', missing: 'more missing facts',
      wrong: 'more wrong facts', paired_correct: 'fewer correct pairs',
      covered: 'fewer decisions', exact: 'fewer complete readings',
    };
    const technical = node('details', '');
    technical.append(node('summary', 'Original research note'), node('p', row.hypothesis));
    id('hypothesis').replaceChildren(
      node('p', m.exact+' complete readings and '+m.false+' wrong approvals.'),
      node('p', row.reasons?.length ? 'Stopped because of '+row.reasons.map(r=>reasons[r] ?? r.replaceAll('_',' ')).join(', ')+'.' : row.cycle ? 'Kept for further study.' : 'Starting point for comparison.'),
      technical);
  }
  function lineage() {
    const rows=data.runs[run.value];
    const chart=id('lineage');
    chart.replaceChildren();
    proposal.replaceChildren();
    let best=0;
    for (const [i,row] of rows.entries()) {
      proposal.add(new Option([row.cycle?'Cycle '+row.cycle:'Starting point',row.id.slice(0,8),row.status].join(' · '),i));
      if (row.status!=='rejected' && row.validation.exact>rows[best].validation.exact) best=i;
    }
    for (const cycle of new Set(rows.map(x=>x.cycle))) {
      const scores=rows.filter(x=>x.cycle===cycle);
      const group=node('div','');
      group.append(node('span',cycle?'Cycle '+cycle:'Starting point'));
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
    for(const title of ['Measure','Atlas v0.1',follow?'Generated':'Starting version',follow?'Follow-up':'Generated'])header.append(node('th',title));
    id('arms').replaceChildren(header);
    const body=id('outcomes-body');
    body.replaceChildren();
    for(const [label,key,denom] of [['All facts correct','exact','n'],['Correct decisions','correct','n'],['Decisions made','covered','n'],['False approvals','false','negatives'],['Wrong facts','wrong'],['Missing facts','missing'],['Correct pairs','paired_correct']]){
      const row=body.insertRow();
      row.append(node('th',label));
      for (const m of systems) row.insertCell().textContent=m[key]+(denom?' / '+m[denom]:key==='paired_correct'?' / '+m.n/2:'');
    }
    id('interpret').textContent=follow?'We stopped this change because it reported more unsupported facts. It used a word list drawn from this group of cases.':'This rule passed, but the program made mistakes on earlier examples. Repeated wording may make the test easier.';
  }
  run.onchange=lineage;
  proposal.onchange=describe;
  policy.onchange=compare;
  lineage();
  compare();
} catch {
  id('hypothesis').textContent='Unable to load the snapshot. See the generated report below.';
}

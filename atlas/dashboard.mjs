const element = id => document.getElementById(id);
const study = element('study');
const family = element('family');
const percent = x => (100*x).toFixed(1)+'%';
const interval = x => x.map(percent).join(' – ');
const names = {
  threshold:'Original Proof cases', fallback:'Fallback', mandatory:'Mandatory',
  exactly_one:'Exactly one', unanimity:'Unanimity', exception:'Exception', override:'Override',
};
const why = {
  accuracy_loss:'lower accuracy', no_exact_gain:'no extraction gain', coverage_loss:'lower coverage',
  false_approval_increase:'more false approvals', unsupported_increase:'more incorrect assertions',
};
const measures = [
  ['All facts correct', x=>percent(x.exact)], ['Likely range for all facts correct',x=>interval(x.exact_ci)],
  ['Decision accuracy',x=>percent(x.accuracy)], ['Decision made',x=>percent(x.coverage)],
  ['Waited',x=>percent(x.abstention)], ['False approvals',x=>x.false_approvals+' / '+x.nonapprovals],
  ['Likely range for wrong approvals',x=>interval(x.false_ci)], ['Incorrect facts',x=>x.wrong_assertions],
  ['Correct decisions with incorrect facts',x=>x.masked_errors], ['Median time',x=>x.median_ms.toFixed(1)+' ms'],
];
try {
  const response=await fetch('./findings.json');
  if (!response.ok) throw new Error();
  const data=await response.json();
  function render(){
    const g=data[study.value][family.value];
    element('caption').textContent=names[family.value]+' · '+g.baseline.n+' paired cases';
    element('status').textContent=(g.reject.length ? 'This rule failed because of '+g.reject.map(k=>why[k]).join(' and ') : 'This rule passed')+
      '. Overall proposal '+data[{first:'selection',scope:'followup',consistency:'final'}[study.value]]+'.';
    const body=element('metrics');
    body.replaceChildren();
    for (const [title,format] of measures) {
      const row=body.insertRow();
      const th=document.createElement('th');
      th.scope='row';
      th.textContent=title;
      row.append(th);
      for (const arm of [g.baseline,g.candidate]) row.insertCell().textContent=format(arm);
    }
    element('pair').textContent='All facts now correct in '+g.paired.wins+' previously missed cases. New mistakes in '+g.paired.losses+'.'+
      (g.dictionary ? ' The word list alone reached '+percent(g.dictionary.exact)+' fully correct readings.' : '');
  }
  function choose(){
    family.replaceChildren(...Object.keys(data[study.value]).filter(k=>names[k]).map(k=>new Option(names[k],k)));
    family.value={first:'fallback',scope:'threshold',consistency:'override'}[study.value];
    render();
  }
  study.addEventListener('change',choose);
  family.addEventListener('change',render);
  choose();
} catch {
  element('status').textContent='Comparison unavailable. See All comparisons below.';
}

import { generate, manifest, openSession, variants } from './platform/environment.mjs';
import { outcome } from './platform/scoring.mjs';

const get = id => document.getElementById(id);
const branch = get('branch');
const names = {
  baseline: 'Unchanged ledger', presentation: 'Presentation change', reorder: 'Record order change',
  unverified: 'Unverified claim', correction: 'Verified correction', missing: 'Missing evidence', conflict: 'Conflicting current records',
};
for (const variant of variants) branch.add(new Option(names[variant], variant));
branch.value = 'correction';
let seed = 38;
let domain = 0;
function render() {
  const world = generate(seed, 3).find(item => item.variant === branch.value && item.group === domain);
  const policy = manifest(world, 'final');
  get('policy').textContent = `${policy.domain}: ${policy.rule} of ${policy.clauses.map(
    clause => `${clause.field} ${clause.op} ${clause.limit}`).join(', ')}. ${policy.policy}`;
  for (const phase of ['initial', 'final']) {
    const rows = openSession(world, phase).call({ tool: 'read' }).records;
    const answer = outcome(world, phase);
    get(phase).textContent = rows.map(({ id, field, value, revision, authority }) =>
      `${id} · ${field}: ${value} · revision ${revision} · ${authority}`).join('\n');
    const label = phase === 'final' ? `${policy.presentation}. ` : '';
    get(phase + '-answer').textContent = `${label}Decision: ${answer.decision}. Evidence: ${answer.citations.join(', ') || 'none'}.`;
  }
}
branch.onchange = render;
get('next').onclick = () => { seed += 137; domain = (domain + 1) % 3; render(); };
render();

try {
  const response = await fetch('./release.json');
  if (!response.ok) throw Error('Result summary unavailable.');
  const release = await response.json();
  const runs = [...(release.controls ?? []), ...release.modelRuns];
  if (runs.length) {
    const select = get('run');
    for (const [index, item] of runs.entries()) {
      select.add(new Option(item.kind ?? `${item.model} · ${item.protocol}`, index));
    }
    function renderResults() {
      const run = runs[Number(select.value)];
      get('intervention').replaceChildren(...variants.map(variant => {
        const row = document.createElement('tr');
        const stats = run.by_variant[variant];
        for (const [i, value] of [names[variant], stats.final_correct, stats.valid_final, stats.cited_final].entries()) {
          const cell = document.createElement(i === 0 ? 'th' : 'td');
          if (!i) cell.scope = 'row';
          cell.textContent = i ? `${value}/${stats.cases}` : value;
          row.append(cell);
        }
        return row;
      }));
    }
    select.onchange = renderResults;
    renderResults();
    get('report-detail').hidden = false;
  }
  if (release.modelRuns.length) {
    const list = document.createElement('ul');
    for (const run of release.modelRuns) {
      const item = document.createElement('li');
      item.textContent = `${run.model} (${({ supplied_ledger_diagnostic: 'supplied-ledger diagnostic', supplied_ledger_schema_diagnostic: 'schema-constrained ledger diagnostic', reactive_agent: 'reactive agent' })[run.protocol]}): ${run.correct}/${run.cases} correct final decisions (${run.groups} groups), ${run.validFinal}/${run.cases} valid final outputs.`;
      list.append(item);
    }
    get('model-results').prepend(list);
  } else {
    get('model-results').prepend('No verified model results in this release. ');
  }
} catch {
  get('model-results').prepend('Could not load model summary. ');
}

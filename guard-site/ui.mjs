import { runDemo } from '/invariance/guard/demo.mjs';
const get = key => document.getElementById(key);

function render() {
  const result = runDemo(Object.fromEntries(['scenario', 'decision', 'evidence'].map(name => [name, get(name).value])));
  get('ledger').textContent = result.snapshot.records.map(row =>
    `${row.id} · capacity ${row.value} · rev ${row.revision} · ${row.authority}`).join('\n');
  get('verdict').textContent = `${result.verdict === 'allow' ? 'Allowed' : 'Blocked'} (${result.reason}). ` +
    `Active revision ${result.snapshot.epoch}, proposal revision ${result.proposal.epoch}. ` +
    `Policy decision: ${result.expectedDecision}. Cited: ${result.proposal.citations.join(', ')}.`;
}
get('evaluate').onclick = render;
render();

const names = { unprotected: 'Unprotected', schema: 'Schema constrained', guard: 'Guard on unprotected proposals',
  schema_guard: 'Guard on schema-constrained proposals', deterministic: 'Deterministic policy' };
try {
  const response = await fetch('./results.json');
  if (!response.ok) throw Error('Results unavailable.');
  const data = await response.json();
  const lines = Object.entries(data.results).map(([name, report]) => {
    const row = document.createElement('tr');
    const final = report.final;
    for (const [i, value] of [names[name], final.wrong_definitive_actions,
      `${final.correct_task_completion}/${final.definitive_opportunities}`, final.unnecessary_abstentions].entries()) {
      const cell = document.createElement(i ? 'td' : 'th');
      if (!i) cell.scope = 'row';
      cell.textContent = value;
      row.append(cell);
    }
    return row;
  });
  get('arms').replaceChildren(...lines);
} catch {
  const cell = document.createElement('td');
  cell.colSpan = 4;
  cell.textContent = 'Results are temporarily unavailable.';
  const row = document.createElement('tr');
  row.append(cell);
  get('arms').append(row);
}

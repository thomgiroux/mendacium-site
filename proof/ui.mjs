import { demo } from './demo.mjs';

const get = id => document.getElementById(id);
function list(id, strings) {
  get(id).replaceChildren(...strings.map(text => {
    const li = document.createElement('li');
    li.textContent = text;
    return li;
  }));
}
function render() {
  const result = demo({ scenario: get('scenario').value, repair: get('repair').checked });
  list('lines', result.lines);
  const problem = result.conflicts.length ? 'Conflicting reports.' : result.gaps.length ? 'Missing reading.' : 'Complete evidence.';
  get('status').textContent = [problem, result.queried ? 'Checked for corrections.' : '',
    'Decision: ' + result.decision + '.'].join(' ');
  list('quotes', result.witnesses.map(w =>
    w.id + ' · ' + w.quote + (result.citations.includes(w.id) ? ' (current)' : ' (replaced)')));
}
get('scenario').onchange = get('repair').onchange = render;
render();
const names = { raw: 'Model alone', guard: 'Guard on model claims', deterministic: 'Fixed word patterns',
  deterministic_repair: 'Word patterns with corrections', validated_model: 'Checked AI answers with corrections', hybrid: 'Proof with corrections' };
try {
  const runs = (await (await fetch('./results.json')).json()).runs;
  const select = get('model');
  for (const run of runs) select.add(new Option(run.name, run.name));
  function report() {
    const { arms } = runs[select.selectedIndex];
    get('metrics').replaceChildren(...Object.entries(arms).map(([method, result]) => {
      const row = document.createElement('tr');
      for (const value of [names[method], result.correct, result.completed, result.abstained, result.exact_extractions]) {
        const cell = document.createElement('td');
        cell.textContent = value;
        row.append(cell);
      }
      return row;
    }));
  }
  select.onchange = report;
  report();
} catch {
  get('model').add(new Option('Results unavailable'));
}

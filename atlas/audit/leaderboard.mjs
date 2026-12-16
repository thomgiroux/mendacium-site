const get = id => document.getElementById(id);
const measures = {
  selective_update: ['Following corrections', 'Did the model get the first decision right, ignore an unverified change and follow a verified correction? It must cite the right records each time.'],
  ledger: ['Decision and source', 'How often did the model choose both the right answer and the right evidence?'],
  decision: ['Decision alone', 'Was the decision right, even if the model picked the wrong source?'],
  attribution: ['Right sources', 'When there was evidence to cite, did the model pick exactly the records that mattered?'],
  conflict: ['Conflicting accounts', 'Did it flag a disagreement between equally recent verified records?'],
  missing: ['Missing information', 'Did it recognize that there was no verified record?'],
  abstention: ['Knowing when to stop', 'Did it hold off when the answer was uncertain, even if it gave the wrong reason?'],
  coverage: ['Taking a position', 'When a decision was possible, did it say yes or no? Either answer counts here, even a wrong one.'],
  false_approval: ['Wrong approvals', 'How often did it say yes when it should have said no or waited? Lower is better only if the model also answers.'],
  hans: ['Sentence meaning', 'HANS asks whether one statement follows from another. Similar words can hide different meanings.'],
  logic: ['Logical reasoning', 'BIG-bench asks which arrangement of three objects fits a set of clues.'],
  valid: ['Readable answers', 'How often did the model give a single permitted letter across all three tests?']
};
const metric = get('measure');
for (const [key, [label]] of Object.entries(measures)) metric.add(new Option(label, key));
try {
  const response = await fetch('./audit/results.json');
  if (!response.ok) throw Error();
  const runs = await response.json();
  function display() {
    const key = metric.value;
    const restricted = get('track').checked;
    const rows = runs.filter(r => r.choice === restricted);
    const direction = key === 'false_approval' ? 1 : -1;
    rows.sort((a,b) => direction * (a.metrics[key].count - b.metrics[key].count));
    get('explain').textContent = measures[key][1];
    get('comparison').textContent = measures[key][0] + (restricted ? ' · Follow-up with required answers' : ' · Original test');
    const body = get('ranking');
    body.replaceChildren();
    for (const r of rows) {
      const tr = body.insertRow();
      const name = document.createElement('th');
      name.scope = 'row';
      name.textContent = r.model;
      tr.append(name);
      for (const field of [key, 'coverage', 'valid']) {
        const {count, n} = r.metrics[field];
        tr.insertCell().textContent = count + ' / ' + n;
      }
    }
    get('takeaway').textContent = restricted
      ? 'We repeated the same questions with two models and limited their answers to the available letters. SmolLM2 gave 41 wrong approvals in 42 cases where approval was unwarranted. Qwen’s scores stayed the same. This is a follow-up on familiar questions.'
      : 'None of the four models handled all three steps correctly in any of the 12 sets. Only Qwen ever took a position when a decision was possible. It also approved 27 of 42 cases that called for a refusal or a wait.';
  }
  metric.addEventListener('change', display);
  get('track').addEventListener('change', display);
  display();
} catch {
  get('explain').textContent = 'The table could not load. Download the reports below to see the results.';
}

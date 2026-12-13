import { createEvent, mergeLogs, packetRows, tactics } from './protocol.mjs';

const get = id => document.getElementById(id);
let rows = new Map();
let imported = [];
let session = [];
let dirty = false;
const mode = () => get('mode').value;
const row = () => rows.get(get('record').value);
const read = async file => {
  if (file.size > 12_000_000) throw Error('File exceeds 12 MB.');
  return JSON.parse(await file.text());
};
const report = message => { get('status').textContent = message; };
const log = events => ({version: 'gold-0.1', events});

function render() {
  const adjudicating = mode() === 'decision';
  for (const id of ['logs-label', 'history', 'outcome-label', 'rights-label', 'rights-evidence']) get(id).hidden = !adjudicating;
  get('editor').hidden = !row();
  if (!row()) return;
  const {text, source} = row();
  get('passage').textContent = text;
  get('source').href = source.url;
  get('locator').textContent = `${source.document_number}, bytes ${source.start_byte}–${source.end_byte}`;
  get('history').textContent = adjudicating
    ? [...imported, ...session].filter(event => event.record === row().id)
      .map(event => `${event.reviewer} · ${event.kind} · ${event.label || event.outcome}\n${event.tactic} ${event.quote}\n${event.notes}`)
      .join('\n\n') || 'No review history imported.'
    : '';
}

for (const [id, definition] of Object.entries(tactics)) get('tactic').add(new Option(id.replaceAll('_', ' '), id));
get('tactic').onchange = () => { get('definition').textContent = tactics[get('tactic').value] ?? ''; };
get('packet').onchange = async () => {
  try {
    if (dirty) throw Error('Export the current session before switching packets.');
    rows = await packetRows(await read(get('packet').files[0]));
    imported = [];
    session = [];
    get('logs').value = '';
    get('record').replaceChildren(...Array.from(rows.values(), (item, index) =>
      new Option(`Record ${index + 1} of ${rows.size}`, item.id)));
    render();
    report(`Loaded ${rows.size} records.`);
  } catch (error) { report(error.message); }
};
get('mode').onchange = render;
get('record').onchange = () => {
  for (const id of ['tactic', 'quote', 'notes']) {
    get(id).value = '';
  }
  get('definition').textContent = '';
  get('label').value = 'uncertain';
  get('rights').checked = false;
  render();
};
get('logs').onchange = async () => {
  try {
    imported = await mergeLogs(await Promise.all(Array.from(get('logs').files, read)), rows);
    report(`Loaded ${imported.length} history events.`);
    render();
  } catch (error) { report(error.message); }
};
get('review').onsubmit = async event => {
  event.preventDefault();
  try {
    const adjudicating = mode() === 'decision';
    const outcome = get('outcome').value;
    const label = adjudicating && outcome === 'quarantine' ? '' : get('label').value;
    const fields = {kind: mode(), reviewer: get('reviewer').value, notes: get('notes').value,
      label, tactic: label === 'confirmed' ? get('tactic').value : '',
      quote: label === 'confirmed' ? get('quote').value.trim() : ''};
    if (adjudicating) Object.assign(fields, {
      outcome, rights_verified: get('rights').checked,
      references: [...imported, ...session].filter(item => item.kind === 'annotation' && item.record === row().id)
        .map(item => item.id).filter((id, index, ids) => ids.indexOf(id) === index),
    });
    const saved = await createEvent(fields, row());
    await mergeLogs([log(imported), log([...session, saved])], rows);
    session.push(saved);
    dirty = true;
    render();
    report(`Saved event ${session.length} in this tab. Export your log to keep it.`);
  } catch (error) { report(error.message); }
};
get('export').onclick = () => {
  const blob = new Blob([JSON.stringify(log([...new Map([...imported, ...session]
    .map(event => [event.id, event])).values()]), null, 2)], {type: 'application/json'});
  const url = URL.createObjectURL(blob);
  const link = Object.assign(document.createElement('a'), {href: url, download: 'gold-review-log.json'});
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  dirty = false;
};
window.addEventListener('beforeunload', event => {
  if (dirty) event.preventDefault();
});

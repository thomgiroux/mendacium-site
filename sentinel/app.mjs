import { MAX_INPUT, parseInput, renderReport } from './core.mjs';
import { analyzeForReview } from './review-runtime.mjs';

const byId = id => document.getElementById(id);
const source = byId('source');
const file = byId('file');
const format = byId('format');
const language = byId('language');
const status = byId('status');
const results = byId('results');
let currentReport = null;
let generation = 0;

function el(tag, value) {
  const element = document.createElement(tag);
  if (value !== undefined) element.textContent = value;
  return element;
}

function invalidate() {
  generation++;
  currentReport = null;
  results.hidden = true;
  byId('summary').textContent = '';
  for (const id of ['stages', 'highlighted', 'findings']) byId(id).replaceChildren();
  status.textContent = '';
  byId('analyze').disabled = false;
}

const headings = {
  appeal_to_fear: 'Using fear to push for action',
  false_dichotomy: 'Presenting only two choices',
  appeal_to_authority: 'Relying on someone’s title',
  scarcity_urgency: 'Pushing for a quick decision',
  social_proof: 'Saying everyone else agrees',
  guilt_shame: 'Using guilt or shame',
  flattery_ingratiation: 'Using praise to win agreement',
  gaslighting: 'Questioning someone’s memory',
  loaded_language: 'Using emotionally charged words',
  appeal_to_tradition: 'Saying it has always been this way',
  appeal_to_nature: 'Saying natural means better',
  slippery_slope: 'Predicting a chain of bad outcomes',
  ad_hominem: 'Attacking the person instead of the argument',
};

function render(doc, result) {
  const count = result.findings.length;
  byId('summary').textContent = (count ? `We found ${count} possible sign${count === 1 ? '' : 's'} of pressure. Check each one in context.`
    : language.value !== 'en' ? 'Please choose English and use English text for this check.'
    : 'No phrases matched our checks. Other forms of pressure may still be present.') +
    (result.omittedCandidates ? ` We only show the first 200 matches. ${result.omittedCandidates} more were left out.` : '');
  const stageLabels = { detection: 'Possible matches', retrieval: 'With examples', criticalReview: 'With notes', adjudication: 'Matches checked' };
  for (const [id, number] of Object.entries(result.stages)) {
    const item = el('div');
    item.append(el('dt', stageLabels[id]), el('dd', String(number)));
    byId('stages').append(item);
  }
  const highlighted = byId('highlighted');
  let cursor = 0;
  for (const { start, end } of result.findings) {
    if (start < cursor) continue;
    highlighted.append(doc.text.slice(cursor, start), el('mark', doc.text.slice(start, end)));
    cursor = end;
  }
  highlighted.append(doc.text.slice(cursor));

  const panel = byId('findings');
  for (const finding of result.findings) {
    const card = el('article');
    card.append(el('h3', headings[finding.label] ?? finding.label.replaceAll('_', ' ')),
      el('p', `${finding.status.replaceAll('_', ' ')} · ${finding.uncertainty} uncertainty`),
      el('blockquote', finding.text), el('p', finding.rationale));
    for (const note of finding.review) {
      if (note.startsWith("Nearby wording")) card.append(el("p", "This might be a quote or an example. Check who is speaking."));
      else if (note.startsWith("An operational")) card.append(el("p", "A real warning or deadline could explain the urgency."));
    }
    card.append(el('p', 'We have no approved comparison examples yet. Read the full passage before drawing conclusions.'));
    panel.append(card);
  }
  results.hidden = false;
  byId('result-title').focus();
}

source.addEventListener('input', invalidate);
format.addEventListener('change', invalidate);
language.addEventListener('change', invalidate);
file.addEventListener('change', async () => {
  invalidate();
  const ticket = generation;
  const selected = file.files[0];
  file.value = '';
  if (!selected) return;
  try {
    if (!/\.(?:txt|json)$/i.test(selected.name)) throw new Error('Choose a TXT or JSON file.');
    if (selected.size > MAX_INPUT * 4) throw new Error('The file exceeds 400 KB.');
    const content = new TextDecoder('utf-8', { fatal: true }).decode(await selected.arrayBuffer());
    if (ticket !== generation) return;
    if (content.length > MAX_INPUT) throw new Error('The file exceeds 100,000 characters.');
    source.value = content;
    format.value = /\.json$/i.test(selected.name) ? 'json' : 'text';
    status.textContent = 'File loaded in this tab.';
  } catch (error) {
    if (ticket === generation) status.textContent = error instanceof TypeError ? 'Save the file as plain text (UTF-8) and try again.' : error.message;
  }
});
byId('sample').addEventListener('click', () => {
  invalidate();
  source.value = 'You are either with us or against us. Everyone already agrees, so sign it now.\n\nThe fire drill announcement said: “There are only two options.” This sentence reports the wording.';
  format.value = 'text';
  language.value = 'en';
  status.textContent = 'Sample loaded. Choose Analyze to check it.';
});
byId('clear').addEventListener('click', () => {
  invalidate();
  source.value = '';
  file.value = '';
  source.focus();
});
window.addEventListener('pagehide', () => {
  invalidate();
  source.value = '';
  file.value = '';
});

byId('analyze').addEventListener('click', () => {
  invalidate();
  const ticket = generation;
  byId('analyze').disabled = true;
  status.textContent = 'Checking the text…';
  try {
    const doc = parseInput(source.value, format.value);
    currentReport = analyzeForReview(doc, language.value);
    render(doc, currentReport);
    status.textContent = 'Analysis complete.';
  } catch (error) {
    if (ticket === generation) status.textContent = error.message;
  } finally {
    if (ticket === generation) byId('analyze').disabled = false;
  }
});

function download(extension, content, type) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const anchor = el('a');
  anchor.href = url;
  anchor.download = `mendacium-sentinel.${extension}`;
  anchor.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

byId('json').addEventListener('click', () => {
  if (currentReport) download('json', JSON.stringify(currentReport, null, 2), 'application/json');
});
byId('report').addEventListener('click', () => {
  if (currentReport) download('txt', renderReport(currentReport), 'text/plain;charset=utf-8');
});
byId('input-panel').hidden = false;

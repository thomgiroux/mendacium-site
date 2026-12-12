import { MAX_INPUT, analyze, parseInput, renderReport } from './core.mjs';

const byId = id => document.getElementById(id);
const source = byId('source');
const file = byId('file');
const format = byId('format');
const mode = byId('mode');
const language = byId('language');
const status = byId('status');
const results = byId('results');
let currentReport = null;
let generation = 0;

const getJson = async path => {
  const response = await fetch(path, { signal: AbortSignal.timeout(8000) });
  if (!response.ok) throw new Error('Static research asset unavailable.');
  return response.json();
};
const assets = Promise.allSettled([getJson('./model-v02.json'), getJson('./evidence.json')]);

function el(tag, value) {
  const element = document.createElement(tag);
  if (value !== undefined) element.textContent = value;
  return element;
}

function link(value, href) {
  const target = new URL(href);
  if (target.protocol !== 'https:' || !['huggingface.co', 'doi.org', 'www.govinfo.gov'].includes(target.hostname)) {
    return document.createTextNode(value);
  }
  const a = el('a', value);
  a.href = target.href;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
  return a;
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

function render(doc, result, evidenceAvailable) {
  const count = result.findings.length;
  const surfaced = result.findings.filter(finding => finding.status === 'potential_tactic').length;
  byId('summary').textContent = `${count} candidate${count === 1 ? '' : 's'} · ${surfaced} potential tactic${surfaced === 1 ? '' : 's'} · ${count - surfaced} need review. ` +
    (result.mode === 'local-model' ? 'Local classifier and rules.' : 'Rules-only demonstration. No model inference.') +
    (result.abstention ? ` ${result.abstention}` : '') +
    (evidenceAvailable ? '' : ' The reference index is unavailable.') +
    (result.omittedCandidates ? ` ${result.omittedCandidates} candidates omitted after the 200-result limit.` : '');
  const stageLabels = { detection: 'Candidates detected', retrieval: 'With references', criticalReview: 'Review notes added', adjudication: 'Candidates assessed' };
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
    card.append(el('h3', finding.label.replaceAll('_', ' ')),
      el('p', `${finding.status.replaceAll('_', ' ')} · ${finding.uncertainty} uncertainty`),
      el('blockquote', finding.text), el('p', finding.rationale));
    for (const note of finding.review) card.append(el('p', note));
    if (finding.model) card.append(el('p', `Local classifier score: ${finding.model.score} (${finding.model.matched} weighted terms).`));
    if (finding.evidence.length || finding.competingEvidence?.length) {
      const refs = el('details');
      refs.append(el('summary', 'Reference examples and provenance'));
      refs.append(el('p', 'Examples illustrate the dataset label. Lexical similarity does not establish that the passage uses the same tactic.'));
      for (const example of finding.evidence) {
        const citation = el('p');
        citation.append(link(`${example.dataset} · ${example.rowId} · line ${example.line}`, example.url));
        if (example.sourceUrl) citation.append(' · ', link(example.sourceName, example.sourceUrl));
        refs.append(citation, el('p', `${example.kind} · ${example.sourceLicense ?? example.datasetLicense} · lexical similarity ${example.similarity}`),
          el('blockquote', example.text));
      }
      for (const alternative of finding.competingEvidence ?? []) {
        const note = el('p');
        note.append('Competing label: ' + alternative.label.replaceAll('_', ' ') + ' · ',
          link(alternative.dataset + ' · ' + alternative.rowId, alternative.url));
        refs.append(note, el('blockquote', alternative.text));
      }
      card.append(refs);
    }
    panel.append(card);
  }
  results.hidden = false;
  byId('result-title').focus();
}

source.addEventListener('input', invalidate);
format.addEventListener('change', invalidate);
mode.addEventListener('change', invalidate);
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
    if (ticket === generation) status.textContent = error instanceof TypeError ? 'The file must be UTF-8 text.' : error.message;
  }
});
byId('sample').addEventListener('click', () => {
  invalidate();
  source.value = 'You are either with us or against us. Everyone already agrees, so sign it now.\n\nThe fire drill announcement said: “There are only two options.” This sentence reports the wording.';
  format.value = 'text';
  language.value = 'en';
  status.textContent = 'Synthetic example loaded.';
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

byId('analyze').addEventListener('click', async () => {
  invalidate();
  const ticket = generation;
  byId('analyze').disabled = true;
  status.textContent = 'Running local analysis…';
  try {
    const doc = parseInput(source.value, format.value);
    const [model, evidence] = await assets;
    if (ticket !== generation) return;
    currentReport = analyze(doc, { model: model.value, evidence: evidence.value, mode: mode.value, language: language.value });
    render(doc, currentReport, evidence.status === 'fulfilled');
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

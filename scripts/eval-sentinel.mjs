import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { analyze, parseInput } from '../sentinel/core.mjs';

const root = new URL('../', import.meta.url);
const read = async path => JSON.parse(await readFile(new URL(path, root), 'utf8'));
const [model, evidence, fixtures] = await Promise.all([
  read('sentinel/model.json'), read('sentinel/evidence.json'), read('tests/fixtures/sentinel-cases.json'),
]);
const heldout = process.argv[2];
const modelLabels = new Set(Object.keys(model.labels));
const testFile = heldout ? await readFile(heldout) : null;
const pinnedDigest = '42494504acb8bb6fa3556fd23d0d246c563e13c13110679685d13c9b69267519';
if (testFile && createHash('sha256').update(testFile).digest('hex') !== pinnedDigest) {
  throw new Error('The test file does not match the pinned Congressional Record release. See README.md.');
}
const cases = testFile ? testFile.toString('utf8').trim().split(/\r?\n/).map(line => JSON.parse(line)).filter(row => {
  const digest = createHash('sha256').update(row.granule_id).digest('hex');
  return Number.parseInt(digest.slice(0, 8), 16) % 5 === 0;
}).map(row => {
  return { id: row.id, text: row.text, benign: row.labels.includes('none'),
    labels: row.labels.filter(label => modelLabels.has(label)) };
}).filter(row => row.benign || row.labels.length) : fixtures;
const rate = (num, den) => den ? Number((num / den).toFixed(4)) : null;

function summarize(results, statuses) {
  let tp = 0, fp = 0, fn = 0, benign = 0, flagged = 0;
  const falsePositiveCases = [];
  for (const { row, findings } of results) {
    const actual = new Set(findings.filter(f => statuses.includes(f.status)).map(f => f.label)
      .filter(label => !heldout || modelLabels.has(label)));
    for (const label of actual) {
      if (row.labels.includes(label)) tp++;
      else fp++;
    }
    for (const label of row.labels) if (!actual.has(label)) fn++;
    if (row.benign ?? !row.labels.length) {
      benign++;
      if (actual.size) {
        flagged++;
        falsePositiveCases.push(row.id);
      }
    }
  }
  return { tp, fp, fn, precision: rate(tp, tp + fp), recall: rate(tp, tp + fn),
    microF1: rate(2 * tp, 2 * tp + fp + fn), benignCases: benign, flaggedBenignCases: flagged,
    benignFalsePositiveRate: rate(flagged, benign), falsePositiveCases };
}

const modes = {};
for (const mode of ['rules-only', 'local-model']) {
  const results = cases.map(row => ({
    row, findings: analyze(parseInput(row.text, 'text'), { model, mode, evidence: heldout ? [] : evidence }).findings,
  }));
  modes[mode] = {
    potentialTactics: summarize(results, ['potential_tactic']),
    includingNeedsReview: summarize(results, ['potential_tactic', 'needs_review']),
  };
}
console.log(JSON.stringify({ suite: heldout ? 'Congress test JSONL, reserved source groups and five shared model labels' : '27 authored smoke cases',
  cases: cases.length, model: model.version, modes }, null, 2));

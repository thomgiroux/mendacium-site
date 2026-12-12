import { readFile } from 'node:fs/promises';
import { analyze, parseInput } from '../../sentinel/core.mjs';

let decoded = '';
for await (const value of process.stdin) decoded += value;
const { rows, version } = JSON.parse(decoded);
const file = version === 'v1' ? 'model.json' : 'model-v02.json';
const model = JSON.parse(await readFile(new URL('../../sentinel/' + file, import.meta.url), 'utf8'));
const run = row => analyze(parseInput(row.text, 'text'), { model, mode: 'local-model', evidence: [] });
for (const row of rows.slice(0, 12)) run(row);
const output = rows.map(row => {
  const start = performance.now();
  const result = run(row);
  return { labels: [...new Set(result.findings.map(finding => finding.label))], time: performance.now() - start };
});
console.log(JSON.stringify(output));

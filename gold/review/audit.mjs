// Read local human-review logs and report how far the candidate is from release.
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { hash, mergeLogs, packetRows } from './protocol.mjs';

const [directory, split, ...paths] = process.argv.slice(2);
if (!directory || !['train', 'validation', 'test'].includes(split)) {
  throw Error('Usage: node gold/review/audit.mjs PRIVATE_DIR train|validation|test [LOG.json ...]');
}
const sourceReport = JSON.parse(await readFile(join(directory, 'report.json'), 'utf8'));
const packet = await readFile(join(directory, `${split}.json`), 'utf8');
if (await hash(packet) !== sourceReport.counts[split].sha256) throw Error('Packet checksum mismatch.');
const rows = await packetRows(JSON.parse(packet));
const logs = await Promise.all(paths.map(async name => JSON.parse(await readFile(name, 'utf8'))));
const events = await mergeLogs(logs, rows);
const decisions = new Map();
const annotators = new Map();
for (const event of events) {
  const target = event.kind === 'decision' ? decisions : annotators;
  if (!target.has(event.record)) target.set(event.record, []);
  target.get(event.record).push(event);
}
const result = { split, candidates: rows.size, adjudicated_positive: 0, adjudicated_benign: 0,
  quarantined: 0, conflicting: 0, pending: 0, minimum_reviewed_per_class: split === 'train' ? 300 : 100 };
for (const id of rows.keys()) {
  const prior = decisions.get(id) ?? [];
  if (prior.length > 1) result.conflicting++;
  else if (!prior.length) result.pending++;
  else if (prior[0].outcome === 'quarantine') result.quarantined++;
  else if ((annotators.get(id) ?? []).some(event => !prior[0].references.includes(event.id))) result.conflicting++;
  else if (prior[0].label === 'confirmed') result.adjudicated_positive++;
  else result.adjudicated_benign++;
}
result.balance_target_met = result.adjudicated_positive >= result.minimum_reviewed_per_class &&
  result.adjudicated_benign >= result.minimum_reviewed_per_class;
console.log(JSON.stringify(result, null, 2));

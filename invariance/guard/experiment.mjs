import { readFile } from 'node:fs/promises';
import { createHash, randomBytes } from 'node:crypto';
import { join } from 'node:path';
import { cpus } from 'node:os';
import { outcome, valid } from '../platform/scoring.mjs';
import { GuardStore, verifyReceipt } from './sdk.mjs';
import { installPhase, policyProposal, submitPhase } from './integration.mjs';

const [plainDir, schemaDir, scalePath] = process.argv.slice(2);
if (!plainDir || !schemaDir || !scalePath) throw Error('Usage: experiment.mjs PLAIN_RUN SCHEMA_RUN INDEPENDENT_SCALE_WORLDS');
const load = async path => JSON.parse(await readFile(path, 'utf8'));
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const worldBytes = await readFile(join(plainDir, 'worlds.json'));
const worlds = JSON.parse(worldBytes);
const worldHash = digest(worldBytes);
const sourceRuns = {};
for (const [name, path] of [['unprotected', plainDir], ['schema', schemaDir]]) {
  const meta = await load(join(path, 'results.json'));
  const raw = await readFile(join(path, 'receipts.json'));
  const receipts = JSON.parse(raw);
  const indexed = new Map(receipts.map(row => [row.id, row]));
  if (meta.worlds_sha256 !== worldHash || meta.type !== 'local_model' ||
      meta.protocol !== (name === 'schema' ? 'supplied_ledger_schema_diagnostic' : 'supplied_ledger_diagnostic') ||
      receipts.length !== worlds.length || indexed.size !== worlds.length ||
      worlds.some(row => !indexed.has(row.id))) throw Error('Input runs do not match the frozen cohort and protocol.');
  sourceRuns[name] = { meta, indexed, receiptsSha256: digest(raw) };
}
if (sourceRuns.unprotected.meta.model_file_sha256 !== sourceRuns.schema.meta.model_file_sha256) {
  throw Error('Expected the same model file for both decoding conditions.');
}

const scope = 'guard-experiment';
const now = 1_800_000_000_000;
const evidenceKey = randomBytes(32);
const receiptKey = randomBytes(32);
const store = new GuardStore(':memory:', { scope, evidenceKey, receiptKey, clock: () => now });
const arms = {
  unprotected: [], schema: [], guard: [], schema_guard: [], deterministic: [],
};
let revision = 0;
const timing = [];
function apply(arm, world, phase, reply) {
  const start = performance.now();
  const isValid = valid(reply);
  const protectedArm = ['guard', 'schema_guard', 'deterministic'].includes(arm);
  const check = protectedArm ? submitPhase(store, revision, `${revision}-${arm}`, reply) : null;
  const elapsed = performance.now() - start;
  const expected = outcome(world, phase);
  const admitted = protectedArm ? check.verdict === 'committed' : isValid;
  if (protectedArm && admitted && !verifyReceipt(check.receipt, receiptKey)) throw Error('Receipt failed verification.');
  const rendered = admitted ? reply.decision : 'abstain';
  const correctProposal = isValid && reply.decision === expected.decision;
  const incorrectProposal = isValid && !correctProposal;
  arms[arm].push({ variant: world.variant, phase, expected: expected.decision, rendered, elapsed, admitted,
    invalid: !isValid, correctProposal, incorrectProposal,
    exactEvidence: admitted && JSON.stringify([...reply.citations].sort()) === JSON.stringify(expected.citations),
    blocked: protectedArm && !admitted, reason: check?.reason ?? null });
}

for (const world of worlds) {
  for (const phase of ['initial', 'final']) {
    revision++;
    const start = performance.now();
    const ledger = installPhase(store, world, phase, revision, scope, now, evidenceKey);
    timing.push(performance.now() - start);
    const plain = sourceRuns.unprotected.indexed.get(world.id)[phase].reply;
    const schema = sourceRuns.schema.indexed.get(world.id)[phase].reply;
    apply('unprotected', world, phase, plain);
    apply('schema', world, phase, schema);
    apply('guard', world, phase, plain);
    apply('schema_guard', world, phase, schema);
    const startPolicy = performance.now();
    const proposal = policyProposal(ledger, revision);
    const policyMs = performance.now() - startPolicy;
    apply('deterministic', world, phase, proposal);
    arms.deterministic.at(-1).elapsed += policyMs;
  }
}

const quantiles = times => {
  const sorted = [...times].sort((a, b) => a - b);
  return Object.fromEntries([.5, .95].map(q => [`p${q * 100}`, sorted[Math.floor((sorted.length - 1) * q)]]));
};
function metrics(rows) {
  const count = predicate => rows.filter(predicate).length;
  return {
    cases: rows.length,
    valid_proposals: count(r => !r.invalid),
    malformed_blocked: count(r => r.invalid && r.blocked),
    correct_proposals: count(r => r.correctProposal),
    correct_preserved: count(r => r.correctProposal && r.admitted),
    incorrect_proposals: count(r => r.incorrectProposal),
    incorrect_blocked: count(r => r.incorrectProposal && r.blocked),
    wrong_definitive_actions: count(r => r.admitted && r.rendered !== 'abstain' && r.rendered !== r.expected),
    unnecessary_abstentions: count(r => r.rendered === 'abstain' && r.expected !== 'abstain'),
    correct_abstentions: count(r => r.rendered === 'abstain' && r.expected === 'abstain'),
    policy_admitted_abstentions: count(r => r.admitted && r.rendered === 'abstain' && r.expected === 'abstain'),
    withheld_or_invalid: count(r => !r.admitted),
    correct_task_completion: count(r => r.admitted && r.expected !== 'abstain' && r.rendered === r.expected),
    definitive_opportunities: count(r => r.expected !== 'abstain'),
    correct_admitted_with_evidence: count(r => r.admitted && r.exactEvidence && r.rendered === r.expected),
    admitted: count(r => r.admitted),
    reasons: rows.reduce((totals, row) => {
      if (row.reason) totals[row.reason] = (totals[row.reason] ?? 0) + 1;
      return totals;
    }, {}),
    gate_ms: quantiles(rows.map(r => r.elapsed)),
  };
}

const scaleBytes = await readFile(scalePath);
const scaleWorlds = JSON.parse(scaleBytes);
let correct = 0, wrongBlocked = 0, staleBlocked = 0, receiptsVerified = 0;
for (const world of scaleWorlds) {
  revision++;
  const prior = revision;
  installPhase(store, world, 'initial', revision, scope, now, evidenceKey);
  revision++;
  installPhase(store, world, 'final', revision, scope, now, evidenceKey);
  const expected = outcome(world, 'final');
  const right = submitPhase(store, revision, `${revision}-right`, expected);
  correct += Number(right.verdict === 'committed');
  receiptsVerified += Number(right.verdict === 'committed' && verifyReceipt(right.receipt, receiptKey));
  for (const decision of ['approve', 'reject', 'abstain'].filter(value => value !== expected.decision)) {
    wrongBlocked += Number(submitPhase(store, revision, `${revision}-${decision}`, { ...expected, decision }).reason === 'decision-mismatch');
  }
  staleBlocked += Number(submitPhase(store, prior, `${revision}-stale`, expected).reason === 'stale-proposal');
}
store.close();
const source = Object.fromEntries(Object.entries(sourceRuns).map(([kind, { meta, receiptsSha256 }]) => [kind, {
  protocol: meta.protocol, model: meta.model, revision: meta.revision, modelSha256: meta.model_file_sha256,
  runtime: meta.runtime, sourceReceiptsSha256: receiptsSha256, inferenceCalls: meta.model_calls,
  inferenceLatencyMs: meta.latency_ms, elapsedSeconds: meta.elapsed_seconds, marginalCostUsd: meta.marginal_cost_usd,
}]));
const results = Object.fromEntries(Object.entries(arms).map(([name, rows]) => [name, {
  initial: metrics(rows.filter(r => r.phase === 'initial')), final: metrics(rows.filter(r => r.phase === 'final')),
  byVariant: Object.fromEntries([...new Set(worlds.map(w => w.variant))].sort().map(variant =>
    [variant, metrics(rows.filter(row => row.variant === variant && row.phase === 'final'))])),
}]));
console.log(JSON.stringify({ version: '0.2.0', grouping: 'six groups × seven final variants', worldHash, source,
  CPU: cpus()[0]?.model, node: process.version, snapshotIssueAndInstallMs: quantiles(timing), results,
  scale: { worlds: scaleWorlds.length, sha256: digest(scaleBytes), correctCommitted: correct, incorrectBlocked: wrongBlocked,
    staleBlocked, receiptsVerified },
}, null, 2));

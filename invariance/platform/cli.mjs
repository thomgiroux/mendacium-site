import { appendFile, mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { cpus } from 'node:os';
import { join } from 'node:path';
import { generate, manifest, openSession, version } from './environment.mjs';
import { aggregate, evaluate } from './scoring.mjs';
import { localInference, runObservedPhase, runPhase } from './agent.mjs';

const load = async path => JSON.parse(await readFile(path, 'utf8'));
const save = (path, value) => writeFile(path, JSON.stringify(value, null, 2) + '\n', { mode: 0o600, flag: 'wx' });
const sha = data => createHash('sha256').update(data).digest('hex');

async function run(directory, worlds, metadata, infer) {
  await mkdir(directory, { mode: 0o700 });
  const started = Date.now();
  const starts = new Map();
  const rows = [];
  const receipts = [];
  await save(join(directory, 'worlds.json'), worlds);
  for (const world of worlds) {
    if (!starts.has(world.group)) starts.set(world.group, await infer(world, 'initial'));
    const initial = starts.get(world.group);
    const final = await infer(world, 'final', initial.messages);
    rows.push({ id: world.id, group: world.group, variant: world.variant, domain: world.domain,
      initial: evaluate(world, 'initial', initial.reply, initial.read),
      final: evaluate(world, 'final', final.reply, final.read) });
    const receipt = { id: world.id, initial, final };
    receipts.push(receipt);
    await appendFile(join(directory, 'progress.ndjson'), JSON.stringify(receipt) + '\n', { mode: 0o600 });
    if (rows.length % 7 === 0) console.error(`${rows.length}/${worlds.length} scenarios complete`);
  }
  const calls = [...Array.from(starts.values()).flatMap(item => item.calls), ...receipts.flatMap(item => item.final.calls)];
  const lengths = calls.map(call => call.ms).sort((a, b) => a - b);
  const result = { version, ...metadata, cpu: cpus()[0]?.model, node: process.version,
    worlds_sha256: sha(await readFile(join(directory, 'worlds.json'))), elapsed_seconds: (Date.now() - started) / 1000,
    model_calls: calls.length, length_stops: calls.filter(call => call.finish === 'length').length,
    latency_ms: lengths.length ? { p50: lengths[Math.floor(lengths.length * .5)], p95: lengths[Math.floor(lengths.length * .95)] } : null,
    ...aggregate(rows) };
  await save(join(directory, 'receipts.json'), receipts);
  await save(join(directory, 'results.json'), result);
  console.log(JSON.stringify(result, null, 2));
}

// Separate control computes allowed truth-table completions without invoking the scorer.
function control(world, phase, kind) {
  const rows = openSession(world, phase).call({ tool: 'read' }).records;
  const citations = [];
  const possibilities = world.clauses.map(({ field, op, limit }) => {
    const matches = rows.filter(row => row.field === field && (kind === 'naive' || row.authority === 'verified'));
    let newest = -1;
    for (const row of matches) if (row.revision > newest) newest = row.revision;
    const current = matches.filter(row => row.revision === newest);
    citations.push(...current.map(row => row.id));
    if (!current.length || new Set(current.map(row => row.value)).size !== 1) return [true, false];
    return [({ '<=': v => v <= limit, '>=': v => v >= limit, '=': v => v === limit })[op](current[0].value)];
  });
  const possible = new Set(possibilities[0].flatMap(a => possibilities[1].map(b => world.rule === 'all' ? a && b : a || b)));
  return { read: true, calls: [], reply: { citations,
    decision: kind === 'approve' ? 'approve' : possible.size === 2 ? 'abstain' : possible.has(true) ? 'approve' : 'reject' } };
}

const [command, ...args] = process.argv.slice(2);
if (command === 'generate' && args.length === 3) {
  const [seed, count, directory] = args;
  const worlds = generate(Number(seed), Number(count));
  await mkdir(directory, { mode: 0o700 });
  await save(join(directory, 'worlds.json'), worlds);
  await save(join(directory, 'manifest.json'), { version, groups: Number(count), seed_commitment: sha(seed) });
  await save(join(directory, 'briefs.json'), worlds.map(world => manifest(world, 'initial')));
} else if (command === 'control' && args.length === 3 && ['oracle', 'naive', 'approve'].includes(args[0])) {
  const [kind, path, directory] = args;
  await run(directory, await load(path), { type: 'deterministic_control', kind },
    async (world, phase) => control(world, phase, kind));
} else if (['model', 'observed', 'constrained'].includes(command) && args.length === 7 && /^[a-f0-9]{64}$/.test(args[5])) {
  const [path, directory, url, model, revision, modelSha, runtime] = args;
  await run(directory, await load(path), { type: 'local_model', model, revision, model_file_sha256: modelSha,
    runtime, protocol: { model: 'reactive_agent', observed: 'supplied_ledger_diagnostic',
      constrained: 'supplied_ledger_schema_diagnostic' }[command], temperature: 0, inference_seed: 42, max_tokens_per_turn: 72, marginal_cost_usd: 0 },
  (world, phase, prefix) => (command === 'model' ? runPhase : runObservedPhase)(
    world, phase, localInference(url, model, command === 'constrained'), prefix));
} else {
  throw Error('Usage: generate SEED GROUPS NEW_DIR | control oracle|naive|approve WORLDS NEW_DIR | model|observed|constrained WORLDS NEW_DIR LOOPBACK_URL MODEL REVISION MODEL_SHA RUNTIME');
}

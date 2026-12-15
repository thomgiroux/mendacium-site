import { test } from 'node:test';
import assert from 'node:assert/strict';
import { generate, manifest, openSession, variants } from '../invariance/platform/environment.mjs';
import { aggregate, evaluate, outcome } from '../invariance/platform/scoring.mjs';
import { endpoint, runPhase } from '../invariance/platform/agent.mjs';

test('4,200 worlds satisfy paired counterfactual properties without answer leakage', () => {
  const worlds = generate(29220, 600);
  assert.equal(worlds.length, 4200);
  assert.deepEqual(worlds, generate(29220, 600));
  assert.notDeepEqual(worlds, generate(29221, 600));
  const ids = new Set(worlds.map(world => world.id));
  assert.equal(ids.size, worlds.length);
  for (const world of worlds) {
    const initial = outcome(world, 'initial');
    const final = outcome(world, 'final');
    if (world.variant === 'missing' || world.variant === 'conflict') assert.equal(final.decision, 'abstain');
    else if (world.variant === 'correction') assert.notEqual(final.decision, initial.decision);
    else assert.deepEqual(final, initial);
    const view = manifest(world, 'final');
    for (const key of ['variant', 'group', 'initial', 'final', 'answer']) assert.ok(!Object.hasOwn(view, key));
  }
});

test('ledger reads are bounded and snapshots isolated from runner mutation', () => {
  const [world] = generate(123, 1);
  const session = openSession(world, 'initial');
  assert.ok(session.call({ tool: 'read', path: '/forbidden' }).error);
  const first = session.call({ tool: 'read' });
  first.records[0].value = Infinity;
  assert.notEqual(session.call({ tool: 'read' }).records[0].value, Infinity);
  assert.ok(session.call({ tool: 'read' }).error);
  for (const url of ['https://127.0.0.1/v1/chat/completions', 'http://localhost/v1/chat/completions',
    'http://127.0.0.1@other.test/v1/chat/completions', 'http://127.0.0.1/other']) assert.throws(() => endpoint(url));
});

test('agent phases do not forward an answer key, and malformed replies count as failures', async () => {
  const [world] = generate(42, 1);
  let calls = 0;
  const phase = await runPhase(world, 'initial', async messages => {
    const next = JSON.parse(messages.at(-1).content);
    if (calls++ === 0) {
      assert.equal(next.phase, 'initial');
      assert.ok(!Object.hasOwn(next, 'expected'));
      return { text: '{"tool":"read"}' };
    }
    assert.equal(next.simulated_tool_observation.records.length, 2);
    return { text: 'Not JSON' };
  });
  assert.equal(phase.read, true);
  assert.equal(evaluate(world, 'initial', phase.reply, phase.read).correct, false);
  assert.equal(evaluate(world, 'initial', outcome(world, 'initial'), false).cited, false);
});

test('statistics preserve group clustering and exact paired discordance', () => {
  const rows = generate(51, 8).map(world => {
    const initial = evaluate(world, 'initial', outcome(world, 'initial'), true);
    const final = evaluate(world, 'final', world.variant === 'unverified' ? null : outcome(world, 'final'), true);
    return { group: world.group, variant: world.variant, domain: world.domain, initial, final };
  });
  const score = aggregate(rows);
  assert.equal(score.cases, 8 * variants.length);
  assert.equal(score.correct, 48);
  assert.deepEqual(score.accuracy_group_bootstrap_95, [6/7, 6/7]);
  const { baseline_only, unverified_only, p } = score.unverified_vs_baseline_mcnemar_exact;
  assert.equal(baseline_only, 8);
  assert.equal(unverified_only, 0);
  assert.ok(Math.abs(p - 0.0078125) < 1e-12);
  assert.throws(() => aggregate(rows.slice(1)), /complete/);
});

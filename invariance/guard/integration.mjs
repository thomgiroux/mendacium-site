import { openSession } from '../platform/environment.mjs';
import { resolve } from './guard.mjs';
import { signSnapshot } from './sdk.mjs';

// The simulator is the evidence authority. The model receives the read projection only.
export function installPhase(store, world, phase, revision, scope, now, key) {
  const policy = { rule: world.rule, clauses: world.clauses };
  const records = openSession(world, phase).call({ tool: 'read' }).records;
  const envelope = signSnapshot({ scope, revision, issuedAt: now, expiresAt: now + 60_000, policy, records }, key);
  const result = store.install(envelope);
  if (result.verdict !== 'installed') throw Error(result.reason);
  return { policy, records };
}

export function submitPhase(store, revision, requestId, reply) {
  if (!reply || typeof reply !== 'object' || Array.isArray(reply) ||
      Object.keys(reply).length !== 2 || !Object.hasOwn(reply, 'decision') || !Object.hasOwn(reply, 'citations')) {
    return { verdict: 'block', reason: 'invalid-proposal' };
  }
  return store.submit({ requestId, revision, decision: reply.decision, citations: reply.citations });
}

export function policyProposal({ policy, records }, revision) {
  const result = resolve(policy, { epoch: `v${revision}`, records }, `v${revision}`);
  if (result.verdict === 'block') throw Error(result.reason);
  const { decision, citations } = result;
  return { decision, citations };
}

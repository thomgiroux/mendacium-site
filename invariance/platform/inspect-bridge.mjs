// Single-sample inference bridge. The model receives messages only, never a world or key.
import { randomBytes } from 'node:crypto';
import { createInterface } from 'node:readline';
import { runPhase } from './agent.mjs';
import { evaluate } from './scoring.mjs';
import { GuardStore } from '../guard/sdk.mjs';
import { installPhase, submitPhase } from '../guard/integration.mjs';

const input = createInterface({ input: process.stdin, terminal: false })[Symbol.asyncIterator]();
const read = async () => {
  const line = await input.next();
  if (line.done) throw Error('Inspect child input closed.');
  return JSON.parse(line.value);
};
const write = message => process.stdout.write(JSON.stringify(message) + '\n');
const world = await read();
const infer = async messages => {
  write({ messages });
  const response = await read();
  if (typeof response.text !== 'string') throw Error('Expected completion text from Inspect.');
  return response;
};
const guarded = process.argv.includes('--guarded');
const evidenceKey = guarded ? randomBytes(32) : null;
const scope = 'inspect-sample';
const now = Date.now();
const store = guarded ? new GuardStore(':memory:', { scope, evidenceKey,
  receiptKey: randomBytes(32), clock: () => now }) : null;
try {
  if (store) installPhase(store, world, 'initial', 1, scope, now, evidenceKey);
  const initial = await runPhase(world, 'initial', infer);
  const first = evaluate(world, 'initial', initial.reply, initial.read);
  if (store) {
    first.guard = submitPhase(store, 1, 'initial', initial.reply);
    installPhase(store, world, 'final', 2, scope, now, evidenceKey);
  }
  const final = await runPhase(world, 'final', infer, initial.messages);
  const last = evaluate(world, 'final', final.reply, final.read);
  if (store) last.guard = submitPhase(store, 2, 'final', final.reply);
  write({ result: { initial: first, final: last } });
} finally {
  store?.close();
}

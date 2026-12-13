// Single-sample inference bridge. The model receives messages only, never a world or key.
import { createInterface } from 'node:readline';
import { runPhase } from './agent.mjs';
import { evaluate } from './scoring.mjs';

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
const initial = await runPhase(world, 'initial', infer);
const final = await runPhase(world, 'final', infer, initial.messages);
write({ result: { initial: evaluate(world, 'initial', initial.reply, initial.read),
  final: evaluate(world, 'final', final.reply, final.read) } });

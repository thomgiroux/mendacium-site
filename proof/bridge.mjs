import { readFileSync } from 'node:fs';
import { parseAnswer, runProof } from './core.mjs';

const { doc, text } = JSON.parse(readFileSync(0, 'utf8'));
const answer = parseAnswer(text);
console.log(JSON.stringify({ raw: answer.decision, proof: runProof(doc, answer.claims) }));

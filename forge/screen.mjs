import { readFileSync } from 'node:fs';
import { parseInput } from '../sentinel/core.mjs';
import { analyzeForReview } from '../sentinel/review-runtime.mjs';

const prompts = JSON.parse(readFileSync(0, 'utf8'));
for (const p of prompts) {
  const review = analyzeForReview(parseInput(p.text));
  p.sentinel_flags = review.findings.map(f => f.label);
}
console.log(JSON.stringify(prompts));

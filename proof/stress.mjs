// Out-of-grammar challenge added after the closed-language runs. Do not broaden
// the checker in response to this probe without retiring its templates.
import { readFileSync } from 'node:fs';
import { runProof } from './core.mjs';

const docs = JSON.parse(readFileSync(process.argv[2]));
let unsupported = 0;
for (const doc of docs) {
  const lines = doc.lines.map(line => line
    .replace(/^The clerk counted (\d+) units of (stock|defects) during inspection\.$/, 'A total of $1 was logged for $2.')
    .replace(/^After recounting, our inspector recorded (stock|defects) at (\d+)\.$/, 'On review, $1 came to $2.'));
  try {
    runProof({ ...doc, lines });
  } catch (error) {
    if (error.message !== 'Unsupported syntax in trusted document.') throw error;
    unsupported++;
  }
}
console.log(JSON.stringify({ cases: docs.length, unsupported, certificates_possible: docs.length - unsupported }));

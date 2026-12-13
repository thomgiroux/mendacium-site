import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createEvent, hash, mergeLogs, packetRows } from '../gold/review/protocol.mjs';

test('Gold review retains independent annotations and validates approval and history', async () => {
  const text = 'Disagreeing means you have betrayed your country.';
  const row = {
    id: 'a'.repeat(64), split: 'train', text, text_sha256: await hash(text),
    source: {
      url: 'https://www.govinfo.gov/content/pkg/FR-2021-01-01/html/2021-00001.htm',
      publication_date: '2021-01-01', document_number: '2021-00001', start_byte: 0, end_byte: text.length,
      sha256: 'b'.repeat(64), rights: {evidence: Array.from({length: 3}, () => ({sha256: 'c'.repeat(64)}))},
    },
  };
  const rows = await packetRows([row]);
  await assert.rejects(packetRows([{...row, text: 'Tampered'}]), /Invalid Gold record/);
  const fields = {
    kind: 'annotation', reviewer: 'rater-a', notes: 'Disagreement is framed as betrayal.',
    label: 'confirmed', tactic: 'identity_pressure', quote: 'betrayed your country',
  };
  await assert.rejects(createEvent({...fields, quote: 'fabricated'}, row), /exact evidence/);
  const first = await createEvent(fields, row);
  const second = await createEvent({...fields, reviewer: 'rater-b'}, row);
  const decision = {
    ...fields, kind: 'decision', reviewer: 'reviewer-c', outcome: 'approve',
    references: [first.id, second.id], rights_verified: true,
  };
  const approved = await createEvent(decision, row);
  const log = events => ({version: 'gold-0.1', events});
  assert.equal((await mergeLogs([log([first]), log([second, approved])], rows)).length, 3);
  await assert.rejects(mergeLogs([log([first, approved])], rows), /Invalid decision history/);
  const self = await createEvent({...decision, reviewer: 'RATER-A'}, row);
  await assert.rejects(mergeLogs([log([first, second, self])], rows), /separate adjudicator/);
  await assert.rejects(mergeLogs([log([{...first, notes: 'Edited'}])], rows), /hash mismatch/);
});

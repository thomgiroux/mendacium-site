import assert from 'node:assert/strict';
import test from 'node:test';
import { datasetsUrl, updateDownloads } from '../scripts/datasets.mjs';

function fixture(id) {
  const field = { hidden: true };
  const card = { dataset: { dataset: id }, querySelector: () => field };
  return { card, field };
}

test('enriches curated cards with validated counts only', async () => {
  const { card, field } = fixture('LeTG/psyop-bench');
  const bad = fixture('LeTG/congress-psyop-dataset');
  const signal = new AbortController().signal;
  await updateDownloads([card, bad.card], async (url, options) => {
    assert.equal(url, datasetsUrl);
    assert.equal(options.signal, signal);
    assert.equal(options.credentials, 'omit');
    return Response.json([
      null,
      { id: 'LeTG/psyop-bench', downloads: 1200, description: '<script>' },
      { id: 'LeTG/congress-psyop-dataset', downloads: '99' },
    ]);
  }, signal);
  assert.deepEqual(field, { hidden: false, textContent: '1.2K downloads' });
  assert.deepEqual(bad.field, { hidden: true });
});

test('leaves catalogue untouched after API failures or malformed responses', async () => {
  const { card, field } = fixture('LeTG/psyop-bench');
  for (const response of [
    () => new Response('', { status: 503 }),
    () => Response.json({ error: 'Unexpected response' }),
    () => new Response('<html>'),
    () => { throw new Error('network error'); },
  ]) {
    await updateDownloads([card], response);
    assert.deepEqual(field, { hidden: true });
  }
});

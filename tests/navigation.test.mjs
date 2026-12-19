import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';

test('all public pages share the black masthead, logo and eight destinations', () => {
  let common;
  for (const path of ['index.html','about.html','contact.html','datasets.html',
    ...['forge','atlas','audit','guard-site','invariance/public','proof','sentinel','provenance','mcp','psyop-bench','psyop-bench/run'].map(p=>p+'/index.html')]) {
    const html = readFileSync(path, 'utf8');
    const header = html.match(/<div class="site-header"[\s\S]*?<\/nav>\s*<\/div>/g);
    assert.equal(header?.length, 1, path);
    assert.match(html, /href="\/assets\/site.css"/);
    assert.match(header[0], /src="\/assets\/mendacium-logo-nav.webp"/);
    const normalized = header[0].replace(' aria-current="page"', '');
    common ??= normalized;
    assert.equal(normalized, common, path);
    assert.equal(common.match(/<a href/g).length, 8);
    assert.doesNotMatch(html, /mask-motion/);
  }
});

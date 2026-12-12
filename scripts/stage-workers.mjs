// Stage the public static site for both production and preview Workers builds.
import { copyFile, mkdir, readdir, rm } from 'node:fs/promises';
import { dirname, extname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const output = join(root, '.cloudflare-dist');
const required = [
  'index.html', 'about.html', 'contact.html', 'datasets.html', 'robots.txt', 'sitemap.xml',
  'scripts/home.js', 'scripts/datasets.mjs', 'downloads/psyop-bench.zip',
  'assets/site.css', 'assets/mendacium-logo-nav.webp', 'assets/mask.bundle.js', 'assets/opera-mask.glb',
  'sentinel/index.html', 'sentinel/app.mjs', 'sentinel/core.mjs', 'sentinel/sparse.mjs',
  'sentinel/sentinel.css', 'sentinel/model-v02.json', 'sentinel/evidence.json',
  'psyop-bench/index.html', 'psyop-bench/run/index.html',
  'provenance/index.html', 'provenance/downloads/manifest.json', 'provenance/downloads/report.md',
  'provenance/downloads/proposals.json',
];
const publicExtensions = new Set(['.png', '.jpg', '.jpeg', '.webp', '.ico', '.svg', '.glb', '.css', '.js']);
const files = new Set(required);

async function collect(directory, accept, optional = false) {
  let entries;
  try {
    entries = await readdir(join(root, directory), { withFileTypes: true });
  } catch (error) {
    if (optional && error.code === 'ENOENT') return;
    throw error;
  }
  for (const entry of entries) {
    if (entry.isFile() && accept(entry.name)) files.add(join(directory, entry.name));
  }
}

for (const directory of ['assets', 'screenshots', 'uploads']) {
  await collect(directory, name => publicExtensions.has(extname(name)));
}
await collect('sentinel', name => name === 'model.json');
await collect('psyop-bench/results', name => /^[a-z0-9-]+\.json$/.test(name), true);
// Keep the installation page deployable when it lands; the stdio server stays local.
await collect('mcp', name => name === 'index.html', true);

await rm(output, { recursive: true, force: true });
for (const file of [...files].sort()) {
  const target = join(output, file);
  await mkdir(dirname(target), { recursive: true });
  await copyFile(join(root, file), target);
}
console.log(`Staged ${files.size} public assets in .cloudflare-dist.`);

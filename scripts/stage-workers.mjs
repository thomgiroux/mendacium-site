import { execFileSync } from 'node:child_process';
// Stage the public static site for both production and preview Workers builds.
import { copyFile, mkdir, readdir, rm } from 'node:fs/promises';
import { dirname, extname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const output = join(root, '.cloudflare-dist');
const required = [
  'index.html', 'about.html', 'contact.html', 'datasets.html', 'robots.txt', 'sitemap.xml',
  'scripts/home.js', 'scripts/datasets.mjs', 'scripts/catalogue.mjs',
  'audit/index.html', 'audit/audit.css', 'audit/app.mjs', 'audit/core.mjs', 'audit/cases.json', 'downloads/psyop-bench.zip',
  'assets/site.css', 'assets/mendacium-logo-nav.webp', 'assets/mask.bundle.js', 'assets/opera-mask.glb',
  'atlas/audit/guide.md', 'atlas/audit/results.json', 'atlas/audit/leaderboard.mjs',
  'sentinel/index.html', 'sentinel/app.mjs', 'sentinel/core.mjs', 'sentinel/sparse.mjs',
  'sentinel/sentinel.css', 'sentinel/review-runtime.mjs',
  'psyop-bench/index.html', 'psyop-bench/run/index.html',
  'provenance/index.html', 'provenance/downloads/manifest.json', 'provenance/downloads/report.md',
  'provenance/downloads/proposals.json', 'provenance/downloads/remediation.json',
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
await collect('psyop-bench/results', name => /^[a-z0-9-]+\.json$/.test(name), true);
// Keep the installation page deployable when it lands; the stdio server stays local.
await collect('mcp', name => name === 'index.html', true);

await rm(output, { recursive: true, force: true });
for (const file of [...files].sort()) {
  const target = join(output, file);
  await mkdir(dirname(target), { recursive: true });
  await copyFile(join(root, file), target);
}
const lab = [
  ...['research.mjs','lab/README.md','lab/experiments.md','lab/lab.json','index.html','atlas.css','dashboard.mjs','findings.json','report.md','summary.md','README.md'].map(name => [`atlas/${name}`,`atlas/${name}`]),
  ...['index.html', 'ui.mjs', 'core.mjs', 'demo.mjs', 'sdk.mjs', 'semantic.md', 'semantic.json', 'transfer.json', 'semantic/sample-output.json', 'example.json', 'verify.py', 'results.json', 'README.md', 'paper.md']
    .map(name => [`proof/${name}`, `proof/${name}`]),
  ...['index.html', 'lab.css', 'lab.mjs', 'release.json'].map(name =>
    [`invariance/public/${name}`, `invariance/${name}`]),
  ...['cli.mjs', 'environment.mjs', 'agent.mjs', 'scoring.mjs', 'verify.py', 'publish_results.py', 'inspect_task.py', 'inspect-bridge.mjs']
    .map(name => [`invariance/platform/${name}`, `invariance/platform/${name}`]),
  ...['guard.mjs', 'sdk.mjs', 'sdk.py', 'integration.mjs', 'demo.mjs']
    .map(name => [`invariance/guard/${name}`, `invariance/guard/${name}`]),
  ...['index.html', 'ui.mjs', 'results.json', 'storage.json'].map(name => [`guard-site/${name}`, `guard/${name}`]),
  ['docs/guard-paper.md', 'guard/paper.md'],
  ['invariance/guard/SDK.md', 'guard/sdk.md'],
  ['docs/invariance-paper.md', 'invariance/methodology.md'],
  ['invariance/PLATFORM.md', 'invariance/reproduce.md'],
];
for (const [source, destination] of lab) {
  const target = join(output, destination);
  await mkdir(dirname(target), { recursive: true });
  await copyFile(join(root, source), target);
}
execFileSync('python3', [join(root, 'scripts/package-proof.py')]);
execFileSync('python3', [join(root, 'scripts/package-audit.py')]);
console.log(`Staged ${files.size + lab.length + 1} public assets in .cloudflare-dist.`);
execFileSync('python3', [join(root, 'scripts/study04.py')]);
execFileSync('python3', [join(root, 'scripts/package-pressure.py')]);
execFileSync('python3', [join(root, 'scripts/package-forge.py')]);

execFileSync('python3', ['-m', 'psyop2.package'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.synthesis.package'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.origin.package'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.lineage.package'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.notices.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.repetition.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.briefs.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.attribution.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.binding.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.entailment.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.semantic.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.qualification.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.alignment.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.summaries.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.repair.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.correction.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.transfer.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.recovery.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.verifiers.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.numbers.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.figures.report'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.extraction.stage'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.methods.stage'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.staged.stage'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.yearprobe.stage'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.crosstopic.stage'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.lengthguard.stage'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.exceptions.stage'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.position.stage'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.exceptionguard.stage'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.reversal.stage'], { cwd: root });
execFileSync('python3', ['-m', 'psyop2.consequence.stage'], { cwd: root });
execFileSync('python3', ['symbiosis/stage.py'], { cwd: root });

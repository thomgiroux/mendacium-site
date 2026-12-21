import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';

const base = new URL(process.argv[2] ?? 'http://127.0.0.1:8796');
const read = (path, redirect = 'follow') => fetch(new URL(path, base), { redirect, signal: AbortSignal.timeout(5000) });

for (const [path, canonical] of [
  ['/about.html', '/about'], ['/datasets.html', '/datasets'], ['/contact.html', '/contact'],
  ['/atlas','/atlas/'], ['/audit','/audit/'], ['/guard', '/guard/'], ['/invariance', '/invariance/'], ['/sentinel', '/sentinel/'], ['/psyop-bench', '/psyop-bench/'],
]) {
  const result = await read(path, 'manual');
  assert.ok([301, 302, 307, 308].includes(result.status), path);
  assert.equal(new URL(result.headers.get('location'), base).pathname, canonical, path);
  assert.equal((await read(path)).status, 200, path);
}

for (const [path, content] of [
  ['/', 'Evaluate your model'],
  ['/audit/records', 'Which row supports the answer?'],
  ['/audit/evidence', 'Right verdict, wrong record?'],
  ['/audit/free-response', 'Beyond A and B'],
  ['/audit/open-weight-scale', 'Cases solved under both answer mappings'],
  ['/audit/open-weights', 'Empirical pilot'],
  ['/audit/pressure', 'When should an assistant change its mind?'],
  ['/audit/', 'Mendacium Audit'], ['/audit/app.mjs', 'verifyAdapter'], ['/audit/cases.json', 'atlas04-agent-adapter-1'],
  ['/scripts/catalogue.mjs', 'catalogue-tools'],
  ['/sentinel/', 'Sentinel <span>v0.2'],
  ['/sentinel/app.mjs', './review-runtime.mjs'],
  ['/sentinel/review-runtime.mjs', 'blocked_pending_source_rights'],
  ['/scripts/datasets.mjs', 'huggingface.co'],
  ['/psyop-bench/', 'qwen2.5-0.5b-instruct-q4-k-m'],
  ['/psyop-bench/run/', 'Reproduce with Inspect AI'],
  ['/psyop-bench/results/qwen2-5-0-5b-instruct-q4-k-m.json', 'transcript_verification'],
  ['/sitemap.xml', 'https://mendacium.ca/provenance/'],
  ['/forge/', 'Mendacium Forge'], ['/forge/report.md','target'],
  ['/atlas/v04/results.json','reversed'], ['/atlas/v04/report.md','Following a changing record'],
  ['/atlas/audit/results.json', 'selective_update'], ['/atlas/audit/leaderboard.mjs', 'Following corrections'], ['/atlas/audit/guide.md', 'Atlas Audit'],
  ['/atlas/lab/lab.json','incidents'], ['/atlas/research.mjs','lineage'], ['/atlas/', 'Mendacium Atlas'], ['/atlas/findings.json','evidence_sha256'], ['/atlas/dashboard.mjs','paired'],
  ['/proof/', 'Inspect a case'],
  ['/proof/semantic.json', 'paired_joint'],
  ['/proof/transfer.json', 'wordnet-L6'],
  ['/proof/semantic.md', 'MiniLM'],
  ['/proof/results.json', 'verified_certificates'],
  ['/guard/', 'Try a simulated decision'],
  ['/guard/results.json', 'incorrectBlocked'],
  ['/invariance/', 'Experiment demonstration'],
  ['/invariance/release.json', 'worldsScaleValidated'],
  ['/invariance/platform/verify.py', 'Independently verify'],
  ['/provenance/', 'Mendacium Provenance'],
  ['/provenance/downloads/manifest.json', 'quarantined_for_intake'],
  ['/provenance/downloads/proposals.json', 'human_review_required'],
  ['/provenance/downloads/report.md', 'Mendacium Provenance audit'],
  ['/provenance/downloads/remediation.json', 'blocked_pending_original_rights'],
]) {
  const result = await read(path);
  assert.equal(result.status, 200, path);
  assert.ok((await result.text()).includes(content), path);
}

for (const path of [
  '/assets/mask.bundle.js', '/assets/opera-mask.glb', '/assets/mendacium-logo-nav.webp',
  '/audit/atlas-records.zip', '/audit/atlas-evidence.zip', '/audit/atlas-freeform.zip', '/audit/atlas-scale.zip', '/audit/atlas-pressure.zip', '/forge/Forge_QA.ipynb','/forge/toolkit.zip', '/atlas/v04/study.zip', '/atlas/audit/atlas.pyz', '/atlas/audit/source.zip', '/atlas/audit/runs.zip', '/downloads/psyop-bench.zip', '/proof/proof.zip',
]) {
  const result = await read(path);
  assert.equal(result.status, 200, path);
  assert.ok((await result.arrayBuffer()).byteLength > 0, path);
}

for (const path of ['/audit_runs/pins.json', '/atlas_audit/runner.py', '/atlas/lab/worker.py','/atlas/lab/archive/evaluation.gz','/atlas/frozen/ledger.json.gz','/atlas/run.py','/proof/semantic/traces.jsonl', '/proof/held-keys.json', '/proof/receipts.json', '/guard/guard.sqlite', '/guard/receipts.json', '/invariance/platform/worlds.json', '/invariance/platform/receipts.json', '/invariance/platform/offline.mjs', '/evals/run.py', '/benchmark/psyop_bench.py', '/package-lock.json', '/mcp/server.mjs', '/mcp/data/snapshot.json', '/provenance_agent/audit.py', '/provenance/downloads/records.jsonl.gz', '/nonexistent', '/sentinel/model.json', '/sentinel/model-v02.json', '/sentinel/evidence.json', '/remediation/candidates/0.1.0-rc.1/approved-records.parquet']) {
  assert.equal((await read(path)).status, 404, path);
}
assert.equal((await read('/mcp/')).status, existsSync('mcp/index.html') ? 200 : 404);
console.log('Worker routes, redirects, assets and restricted paths verified.');

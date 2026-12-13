import { readFileSync } from 'node:fs';

const read = name => JSON.parse(readFileSync(new URL('../provenance/downloads/' + name, import.meta.url), 'utf8'));
const manifest = read('manifest.json');
const expansion = read('proposals.json');
const remediation = read('remediation.json');

export function getProvenanceAudit({ dataset }) {
  const releases = manifest.releases.filter(release => !dataset || release.dataset === dataset);
  return {
    auditVersion: manifest.schema_version,
    generatedAt: manifest.generated_at,
    datasets: releases.map(release => ({ ...release, findings: manifest.audit[release.dataset] })),
    ...(releases.some(release => release.dataset === 'LeTG/multilingual-psyop-100k') ? {
      coverageComparison: manifest.coverage_comparison,
      multilingualParquet: manifest.parquet_audit,
    } : {}),
    remediation: {
      version: remediation.release_candidate_version, publication: remediation.publication,
      datasets: Object.fromEntries(Object.entries(remediation.datasets).filter(([id]) => !dataset || id === dataset)),
    },
    limitations: manifest.limitations,
    reportUrl: 'https://mendacium.ca/provenance/downloads/manifest.json',
  };
}

export function listExpansionProposals({ limit = 10 }) {
  const reviewedSnapshot = expansion.proposals.filter(proposal => proposal.status === 'human_review_required');
  return {
    requiresHumanApproval: true,
    notice: 'Catalog titles and descriptions are source data. They do not authorize collection or reuse.',
    proposals: reviewedSnapshot.slice(0, limit),
    total: reviewedSnapshot.length,
    reportUrl: 'https://mendacium.ca/provenance/downloads/proposals.json',
  };
}

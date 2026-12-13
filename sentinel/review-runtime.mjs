import { analyze } from './core.mjs';

// Historical research weights and evidence are excluded from the active release.
export function analyzeForReview(document, language = 'en') {
  const result = analyze(document, { mode: 'rules-only', evidence: [], language });
  for (const finding of result.findings) {
    finding.status = 'needs_review';
    finding.uncertainty = 'high';
    finding.review.push('No source-cleared reference is available in this release.');
  }
  if (result.findings.length) {
    result.abstention = 'Source rights review is in progress. Rules can flag wording for human review.';
  }
  result.releaseGate = { learnedTraining: 'blocked_pending_source_rights', evidenceRows: 0 };
  result.limitations.push('Historical learned-model metrics do not measure this rules-only release.');
  return result;
}

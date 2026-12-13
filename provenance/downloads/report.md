# Mendacium Provenance audit

Run time (UTC) 2026-12-12T21:51:56.254116+00:00

Current releases were inventoried. The quarantine applies to proposed intake or reuse. No upstream data was changed.

| Release | Rows | Intake quarantine | Exact source match |
| --- | ---: | ---: | ---: |
| LeTG/congress-psyop-dataset | 6,925 | 6925 | 190 |
| LeTG/multilingual-psyop-100k | 100,000 | 100000 | 0 |
| LeTG/psyop-bench | 96 | Benchmark only | 0 |

## Findings

### LeTG/congress-psyop-dataset

Flags:
- annotation disagreement on duplicate: 6
- duplicate normalized text: 280
- normalized text cross split: 88
- original record rights not established: 6,925
- record trace not verified: 6,735

Trace statuses:
- exact normalized match: 190
- excerpt not found: 317
- granule not sampled: 6,410
- invalid granule: 8

Original repository corpus licenses:
- unverified at corpus scope: 6,925

### LeTG/multilingual-psyop-100k

Flags:
- annotation model missing: 100,000
- duplicate normalized text: 1
- original record rights not established: 100,000
- public benchmark 12word overlap: 1,097
- record trace not verified: 100,000

Trace statuses:
- corpus or package only: 100,000

Original repository corpus licenses:
- CC-BY-4.0: 30,000
- CC0-1.0: 67,000
- unverified at corpus scope: 3,000

### LeTG/psyop-bench

32 public base items. Only aggregate diagnostics are published.

## Published representation coverage

| Split | Audited JSONL rows | Dataset card declared rows |
| --- | ---: | ---: |
| train | 80,000 | 169,989 |
| test | 20,000 | 20,000 |

A count discrepancy shows different release representations.

The optional full Parquet pass audited 189,989 rows separately.

- jsonl only record ids: 0
- parquet only record ids: 89,989
- shared id label differs: 0
- shared id text differs: 0
- shared record ids: 100,000

### Parquet flags

- duplicate normalized text: 1
- original record rights not established: 189,989
- public benchmark 12word overlap: 1,131
- record trace not verified: 189,989

## Review required

- A dataset or corpus license does not establish rights to redistribute an individual source record.
- GovInfo verification uses a bounded deterministic sample. A text match does not establish speaker authorship or resolve third-party material.
- Multilingual corpus and package references are not exact record locators.
- Duplicate counters count subsequent occurrences. Annotation disagreements are review signals, not ground-truth corrections.
- Contamination flags use published source IDs and 12 consecutive normalized words. Common text can produce false matches. No private benchmark test is accessed.
- Expansion proposals require human approval of original-record rights, scope, and exact locators. Nothing is published automatically.

Discovery produced 4 review proposals and 0 lookup errors.
See the companion JSON files for upstream receipts and expansion proposals.

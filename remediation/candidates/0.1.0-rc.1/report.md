# Mendacium remediation report

Candidate 0.1.0-rc.1. Run 2026-12-13T01:39:42.544268+00:00 UTC.

Official GovInfo granules sampled: 40.

| Dataset | Original rows | Structural review candidates | Cleared for release |
| --- | ---: | ---: | ---: |
| LeTG/congress-psyop-dataset | 6,925 | 1,974 | 0 |
| LeTG/multilingual-psyop-100k | 189,989 | 68,600 | 0 |

## LeTG/congress-psyop-dataset

| Quality metric | Before | After structural screen |
| --- | ---: | ---: |
| normalized duplicate occurrences | 280 | 0 |
| cross split normalized groups | 69 | 0 |
| cross split source groups | 283 | 0 |

Flags may overlap.

- conflicting duplicate text: 13
- duplicate removed: 280
- train source group reserved for test: 4,854

Original-source trace outcomes:

- exact normalized match: 207
- excerpt not found: 431
- granule not sampled: 6,279
- invalid granule: 8

Rights review remains required for all structurally retained records.


## LeTG/multilingual-psyop-100k

| Quality metric | Before | After structural screen |
| --- | ---: | ---: |
| normalized duplicate occurrences | 1 | 0 |
| cross split normalized groups | 0 | 0 |
| cross split source groups | 8,868 | 0 |

Flags may overlap.

- duplicate removed: 1
- source group unresolved: 44,885
- suspected public benchmark span overlap: 1,131
- train source group reserved for test: 76,258

Original-source trace outcomes:

- original record locator unresolved: 189,989

Rights review remains required for all structurally retained records.


## Multilingual format and annotation reconciliation

- ambiguous canonical split ids: 0
- annotation model verified from parquet: 100,000
- canonical unique split ids: 189,989
- jsonl rows before: 100,000

## Release gate

Learned training and excerpt retrieval remain paused.
Overlap flags assess public benchmark text and do not establish prior training exposure.
Publication requires human approval. This pipeline makes no changes to Hugging Face.

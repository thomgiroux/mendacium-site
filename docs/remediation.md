# Mendacium dataset remediation and expansion

Candidate version `0.1.0-rc.1` starts from the Provenance v0.1 snapshot.
The pipeline re-reads the pinned Hub files and checks each file digest
against that snapshot before processing rows. All operations are reads
or local staging writes. There is no Hugging Face publishing command.

## Reproduce

Use Python 3.12 and install `pyarrow==24.0.0` in an isolated environment.
Select new output directories.

```sh
python -m remediation.pipeline --out remediation-runs/rc1
python -m remediation.report remediation-runs/rc1/release-candidate.json
python -m remediation.proposals --out remediation-runs/expansion-review.json
python -m unittest discover -s remediation/tests
npm test
```

The audit accepts no arbitrary remote URL or credentials. It uses the
approved repository client, a 60-request limit, and a 320 MB transfer
limit. Proofs and decisions are local artifacts. The PR contains the
versioned release manifest, representative decision receipts, report,
and empty publication candidates in both Parquet and JSONL. The full
decision inventory and metadata crosswalk are reproducible locally rather
than deployed as website assets.

## Before and after

| Corpus | Input rows | Rows after the structural screen | Normalized duplicate occurrences | Cross-split normalized groups | Cross-split known source groups |
| --- | ---: | ---: | ---: | ---: | ---: |
| Congressional Record | 6,925 | 1,974 | 280 → 0 | 69 → 0 | 283 → 0 |
| Multilingual Parquet | 189,989 | 68,600 | 1 → 0 | 0 → 0 | 8,868 → 0 |

The resulting sets are structural review candidates only. The original
test split takes precedence. Training rows from a source group present
in test are excluded even when the test row itself is quarantined.
Congress uses the granule locator. Multilingual groups use the available
corpus, DOI, country, parliament and date. Both corpora are also screened
for shared normalized text and known cross-corpus GovInfo day packages.
A source group with insufficient metadata is quarantined. These rules
remove measured leakage under the known keys and leave unknown
original-source and semantic leakage unresolved.

Duplicate-only rows are removed deterministically. Divergent labels or
texts on the same record ID, or conflicting labels on duplicate text,
require review. Counts for flags can overlap. The decisions file retains
pinned public-row locators and hashes, without reproducing the text.

## Representation and metadata reconciliation

Parquet is the canonical representation in this candidate because it
matches the dataset card, contains 189,989 distinct split/record keys
and carries the annotator model field. Each of the 100,000 legacy JSONL
records matched exactly one same-split Parquet row on every other field.
The pipeline emits one metadata backfill receipt per match with both row
hashes and the exact observed annotator model ID. It does not infer any
model ID from text, timing, or a neighboring record.

Publication candidates use the same export schema for Parquet and JSONL.
Both contain zero rows pending original-source clearance. The canonical
representation and metadata receipts resolve the format discrepancy
for review without changing a published dataset.

## Benchmark overlap and original-source review

The public PSYOP-Bench revision is pinned. A recorded source ID match,
full normalized containment of at least 30 words, or a shared contiguous
span of at least 60 words covering half the shorter passage counts as
confirmed evidence of a shared passage. The weaker 12-word screen is
retained as a suspicion flag. None of the 1,131 multilingual alerts met the
stronger criteria in this run. All 1,131 remain withheld for review.
The pipeline never searches private benchmark items, and overlap
evidence cannot establish training exposure.

The Congressional Record audit sampled 40 official granules, up from 16
in Provenance v0.1. It located 207 exact normalized passage matches
(up from 190), including 56 among the structurally retained records.
The receipts carry forward normalized trace offsets and original document hashes. GovInfo describes third-party exceptions to
its general reuse policy. A text match and government publication
therefore leave original authorship and record-level rights for human
review. Multilingual rows still lack exact original-record locators.
No rows are cleared for publication, model training or MCP excerpts.

## Expansion and approved intake

The three GovInfo collections resolve to official year indexes containing
194 day packages for 2024, 216 for 2025 and 186 for 2026 in this snapshot.
They remain pending granule-by-granule rights review. The Dutch Dataverse
deposit states CC BY 4.0 at corpus scope and lists 19 files. Its description
covers parliamentary voting behaviour from 1922 to 2025, so it is outside
speech intake. [Pinned review receipts](../remediation/candidates/0.1.0-rc.1/expansion-review.json)

A human reviewer can supply a private JSON array of up to 20 per-record
GovInfo approvals to the currently implemented intake adapter. Each entry
requires the official granule ID, exact quotation, source SHA-256,
GovInfo policy URL and SHA-256, attribution, approval ID, reviewer,
approval date and an explanation of original federal authorship. The
literal fields `origin: "original_official_federal_work"`,
`source_license: "US-public-domain"` and
`contains_third_party_material: false` must reflect that documented review.
The tool checks pinned bytes, exact quotation text with whitespace
normalized, duplicate text, reserved test packages, and the public
benchmark overlap screen. Missing or inconsistent evidence is quarantined.
Accepted items are unannotated and require separate annotation and release
approval. This adapter supports exact GovInfo quotations. Repository-level
CC0 or CC BY 4.0 by itself is insufficient for other inputs.

```sh
python -m remediation.ingest --approvals reviewed-approvals.json \
  --inventory remediation-runs/rc1 --out remediation-runs/intake
```

Keep approvals and full decisions local. No automated publication step is
provided. An authorized reviewer must approve the exact final candidate
before anyone creates or modifies a Hugging Face dataset.

## Sentinel and MCP release gate

Active browser and MCP analysis use rules for human review only.
The historical v0.2 learned model, evidence index and its measured metrics
remain in the repository for explicit historical reproduction. The Worker
excludes the historical weights and excerpts. Historical training commands
require the `--historical-reproduction` flag.

MCP exposes dataset and audit metadata while returning an empty active
excerpt index. Historic handles are withheld and rules-only results carry
an abstention. Benchmark metadata and pinned taxonomy remain available.

- [Versioned candidate manifest](../remediation/candidates/0.1.0-rc.1/release-candidate.json)
- [Generated before-and-after report](../remediation/candidates/0.1.0-rc.1/report.md)

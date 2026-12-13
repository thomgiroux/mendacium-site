# Mendacium Provenance v0.1

The audit agent discovers source candidates, checks pinned release bytes, compares
source-rights evidence and record locators, and emits review artifacts. It has no
credentials, dataset mutation path, or automatic publication step.

## Reproduce

Run from the repository root with Python 3.12 or later.

```sh
python -m unittest discover -s provenance_agent/tests
python -m provenance_agent.audit --out provenance-runs/jsonl
```

For the reviewed snapshot’s expanded audit, install `pyarrow==24.0.0` in an
isolated environment and run:

```sh
python -m provenance_agent.audit --include-parquet --out provenance-runs/expanded
```

Both modes require a new output directory. JSONL mode limits source transfers
to 160 MB. Expanded mode raises that limit to 320 MB to audit the two additional
pinned Parquet files. Each run limits origin requests to 60, controls per-response
sizes, and samples at most 20 GovInfo granules. The default is 16. Requests use
fixed institutional hosts and an explicit Hub CDN allowlist, including redirects.
No paid inference or API service is used.

## Decisions and evidence

- **Discovery.** The agent reads the GovInfo Congressional Record sitemap and
  a bounded Harvard Dataverse API query. It checks Dataverse rights metadata
  and screens titles for relevant records. Each candidate carries a locator
  and evidence receipt. A human must check official origin, rights exclusions,
  and usable record-level IDs before approval.
- **Rights.** A Hub release label and a publisher’s corpus-level CC0 or CC BY
  4.0 declaration are recorded separately from original-record rights. The
  agent accepts exact Creative Commons license terms and declared rights
  from the approved repository responses. GovInfo’s policy has exceptions
  for embedded third-party content. An automated source-text match alone
  therefore never clears a record for reuse. [GovInfo policy](https://www.govinfo.gov/about/policies)
- **Trace.** A congressional granule ID maps to its official source file.
  A deterministic sample checks whether Unicode-normalized, case-folded
  text occurs verbatim in that file. Successful rows contain the source
  hash and character offsets in normalized source text. A DOI or Congressional
  Record day package without a precise locator is recorded at corpus or package
  scope. There is no nearest-neighbor fallback to a fabricated citation.
- **Integrity.** The agent records duplicate IDs, normalized-text collisions,
  cross-split occurrences, labels that disagree on duplicate text, incompatible
  taxonomy values, missing annotator model IDs and invalid confidence values.
  The report counts subsequent duplicate occurrences, so counts do not imply
  the same number of distinct groups or independently verified errors.
- **Benchmark scope.** The agent checks public item variants for structural
  consistency, looks up known source IDs, and flags shared 12-word spans.
  A common phrase can cause a false match. The audit cannot measure actual
  training exposure or overlap with any private split. The reports contain
  no benchmark items, source excerpts, pressure turns, or answer keys.

## What the audit found

The 12 December 2026 run audited 6,925 Congressional Record JSONL rows,
100,000 multilingual JSONL rows, and 96 public PSYOP-Bench variant rows.
The Parquet pass is reported separately so that shared rows are not counted
as independent observations.

- **Congress.** 280 normalized duplicate occurrences, including 88 across
  train/test and six with annotation disagreement. Of 507 rows attached
  to sampled official granules, 190 matched exactly after normalization.
  Another 317 could not be matched by this procedure. Eight rows had
  unsupported granule locators and 6,410 were outside the granule sample.
  Exact-text failures warrant source review and do not establish that a
  passage never appeared in the source.
- **Multilingual JSONL.** The card declares 169,989 training rows, while the
  published JSONL contains 80,000. Both list 20,000 test rows. All 100,000
  audited JSONL rows lacked an annotator model field. The original repositories
  supplied CC0 terms for corpora referenced by 67,000 rows and CC BY 4.0
  terms for corpora referenced by 30,000. These metadata records do not trace
  each chunk to a precise original document. The remaining 3,000 contained
  Congressional Record package references without verified corpus-scope
  licensing. There were 1,097 public benchmark span flags.
- **Multilingual Parquet.** The two published Parquet files contain 189,989
  rows, matching the card. All 100,000 JSONL IDs also occur in Parquet,
  with the same normalized text and primary labels. Parquet adds 89,989 IDs
  and all its rows carry an annotator model ID. It contains 1,131 public
  benchmark span flags. Those counts describe this representation and should
  not be added to the JSONL flags.
- **PSYOP-Bench.** All 32 public base items had the expected three variants
  and passed the structural checks. This is an aggregate audit of the
  public release. Authored dialogue and evaluation items are excluded from
  the dataset-intake path.
- **Intake.** No audited public-record row was cleared for reuse. That includes
  correctly traced excerpts whose original-record rights still require human
  review. The released datasets are unchanged. Four discovery proposals
  require follow-up before any dataset expansion.

## Artifacts and review

| File | Contents |
| --- | --- |
| `manifest.json` | Pinned releases and file hashes, source-repository licensing receipts, coverage, and aggregate issue counts |
| `records.jsonl.gz` | Pinned row locator, record hash, trace evidence and flags. JSONL hashes cover line bytes without terminators. Parquet hashes cover the deterministic sorted-key JSON representation of each row, with a 1-based row locator. |
| `quarantine.jsonl.gz` | Original release path, locator, digest and reason codes for material excluded from automatic intake |
| `report.md` | Downloadable research summary |
| `proposals.json` | Discovery evidence and review tasks |

The audit records flags in place by reference. It does not copy source text into
review artifacts. The website and MCP ship the three reviewed aggregate files
only. Record-level artifacts are excluded from the static Worker upload.

The scheduled workflow runs every Tuesday at 08:19 UTC on the public
repository’s standard GitHub-hosted runner. The audit job is restricted to the
default branch of a public repository, capped at eight minutes, and requires no
secrets. The job uses read-only repository permissions and stores audit output
for seven days. GitHub schedules can be delayed or disabled for inactivity.
Scheduled output does not update the website, merge a PR, or publish data.
Release snapshots are reviewed and committed manually.

## MCP

`get_provenance_audit` returns the reviewed aggregate snapshot, optionally
filtered by Mendacium dataset ID. `list_expansion_proposals` reads the proposals
with an explicit human-review status. MCP performs no discovery at request time.
Its existing `verify_provenance` tool verifies the integrity of the bundled
row and does not clear intake rights.

- [Reviewed audit report](../provenance/downloads/report.md)
- [Reviewed manifest](../provenance/downloads/manifest.json)
- [Expansion proposals](../provenance/downloads/proposals.json)

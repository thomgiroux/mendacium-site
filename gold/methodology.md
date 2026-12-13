# Mendacium Gold v0.1
## A source-traceable pilot for human annotation of influence tactics

### Abstract

Mendacium Gold tests whether independent reviewers can identify six observable influence tactics in official English executive prose while preserving paragraph-level provenance. We staged 1,000 candidate excerpts from 603 signed U.S. presidential instruments. The corpus contains 600 development training, 200 validation, and 200 sequestered test candidates. Each split contains equal numbers of proclamations and executive orders. These are sampling strata. Human annotation, class balancing, and release approval are pending.

### Source material and reuse

Discovery uses the Office of the Federal Register API. The text comes from GovInfo’s Federal Register edition. The rule admits presidential proclamations and executive orders with matching document identifiers and signed-instrument boundaries. Official-capacity authorship supports the U.S. public-domain basis under [17 USC § 101](https://www.govinfo.gov/link/uscode/17/101?link-type=html) and [17 USC § 105](https://www.govinfo.gov/link/uscode/17/105?link-type=html). The [GPO policy](https://www.govinfo.gov/about/policies#copyright) explicitly distinguishes federal authorship from third-party material. Automated exclusions cover visible quotations, annex and schedule references, and formatting indicating tables or graphics. These filters cannot resolve implicit quotations or source-specific restrictions. A human adjudicator checks reuse for each admitted record.

### Sampling and split protocol

The unit is a 40–145-word paragraph from the body of the signed instrument, with whitespace collapsed for annotation. The packet preserves the original HTML hash and exact UTF-8 byte locator, document ID, URL, and legal snapshots. Discovery covered 1,495 ordinary-numbered documents. Of those, 1,435 supplied 8,296 eligible paragraphs. An initial extraction using 2021–24 yielded 912 candidates and missed the document-type quotas. We broadened the date range before collecting labels. This change used coverage and format counts only.

Training uses publication years 2020–21, validation uses 2022–23, and test uses 2024–25. Keep all passages of a document in its original block. Rank eligible records within split with a private, committed seed digest and cap at four passages per instrument. Give the test block first priority when accepting records. The deduplicator checks exact normalized token matches and five-token shingle containment of at least 70% of the shorter shingle set. It skipped 9 exact and 57 near matches during selection. The public PSYOP-Bench Track A archive screen withheld zero passages under the exact shared 12-token subsequence rule across 96 items. Semantic overlap, private benchmark exposure, and past pretraining ingestion remain unmeasured. Document templates, recurring themes, and distribution changes across administrations may affect benchmark scores.

### Independent annotation and release design

Two raters annotate separately under the [guidelines](guidelines.md). A third reviewer adjudicates against the passage and official record, signs off on source rights at record level, and logs dissent, unresolved rights, and uncertain labels. Report pre-adjudication three-way agreement, raw agreement and Cohen’s kappa, positive agreement and label-level counts, and the share withheld for uncertainty or licensing. Report confusion matrices and enough denominator detail to reproduce all summaries. Report clustered uncertainty intervals by resampling documents. For models, report precision, recall, F1, benign false-positive rate and abstention rate with document-bootstrap intervals. Show coverage and scores for both decision-only and abstention-as-error views. Report missing labels or undersized strata explicitly.

The publication target is 300 final benign and 300 final positive training labels, and 100 of each in validation and test. Publish per-tactic and document-type distributions so source type cannot be mistaken for class. Natural prevalence cannot be inferred from a balanced set. If this pool cannot supply enough approved cases, draw additional passages with the same documented process under a new receipt before model testing. Keep the test steward independent of model development. Freeze rubric, taxonomy, split membership, and scoring before a final model run. Do not tune on the final test block. Keep test labels and seed out of public repositories and model-development workspaces. Maintain access logs and retire exposed test sets.

### Current status and limitations

All 1,000 excerpts were verified against the original byte ranges and the pinned source snapshots. There are no human-approved annotations yet, so label balance, rater agreement, and performance are unmeasured. This pilot covers two genres of federal executive communication. It does not establish portability to informal conversation, other jurisdictions, multilingual text, or manipulation intent.

A release steward must sign off separately on publication and any Sentinel training run. For public release, explicitly decide whether to release test inputs and retain labels, or keep the entire test block stewarded. The code stages and audits locally and provides no publisher or training command.

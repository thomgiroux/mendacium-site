# Forge 0.2 | Offline QA for daily annotations

This companion reads exported files. It never runs the annotation notebook, changes prompts, loads keys, requests annotations, alters the ledger, publishes records or starts training. Reference interface checked against the Mendacium-Daily Gemini notebook, Git blob 00ca2b432af372555054ca32bdf411e1e1572da1, including the Mistral lane. No private notebook code, saved outputs or real records are bundled.

## First run

Download Forge_QA.ipynb and open in local Jupyter or Colab. Run all cells with DEMO enabled. The fictional example should show three matched pairs, two agreements and one missing ledger output. Use a local runtime for private data. Hosted Colab is a remote computer even with no API calls. It may save cell output. Never share the run directory or a used notebook. JSONL uses only Python standard libraries. Parquet needs a runtime with PyArrow installed, tested with 20.0.0. No installation cell is included.

Switch DEMO off and edit FILES. Select complete, unchanging local snapshots and a new private output path outside the source tree. Keep a single writer per directory. For local command line use Python 3.11+ from the extracted toolkit

    python3 forge/qa.py demo forge-runs/example
    python3 forge/qa.py manifest.json forge-runs/day-01

A manifest is a JSON list. Relative paths start at the current working directory. Replace the paths, omit unavailable inputs and repeat entries for multiple shards. Split means research partition. Lane means provider. The two stay separate. Provide an explicit model, revision or run_id only when established by your run notes. Revisions and runs can fill missing values. A missing annotator_model is always flagged.

```json
[
  {"role":"ledger","path":"used_chunks_ledger.parquet"},
  {"role":"clean","path":"clean.parquet"},
  {"role":"gemini","path":"gemini_DAY.parquet","split":"train"},
  {"role":"mistral","path":"annotations.jsonl","split":"train"},
  {"role":"failures","path":"failures.jsonl"},
  {"role":"gold","path":"gold_labeled.parquet"}
]
```

* Ledger rows need chunk_id. Always include one or more annotation files. Choose the raw or the final version of a run. Including both creates duplicates. Never mix a backup ledger with the current ledger. Run separate audits for separate historical checkpoints.
* Both lanes use chunk_id, label, confidence and annotator_model. IDs are trimmed strings or integers. The exact 14 lowercase labels are in qa.py. Confidence must be numeric from zero to one. Missing values are never imputed. Mistral run_id and pack_mode are retained. A model alias does not prove the serving version.
* Clean records can fill text, language and a document locator for sparse Gemini rows. Use source_id, document_id, granule_id or source_url consistently. Text is compared after case, punctuation and whitespace normalization. Split overlap checks compare IDs, text and document locators across explicit partitions. Shared locators deserve investigation. This cannot detect every paraphrase or a source hidden behind different identifiers.
* Optional gold requires chunk_id and label. Add text, language and locator where available. Gold agreement is a comparison with supplied labels, meaningful as accuracy only with independent, reliable references. Inspect overlap flags first. Gold-linked training rows cannot enter the review shortlist. Keep final test references sealed during development.
* Optional responses is a separate local JSONL export. Each row needs expected (positive batch size) and raw (string containing a JSON array of n, label and confidence objects with positions 1 through expected exactly once). Strict validation flags incomplete, malformed and extra-position batches. It does not retry, repair or reproduce permissive parsing. Without raw responses we cannot distinguish a parser fallback from a genuine 0.5 confidence. Do not supply provider logs containing secrets.

## Interpret and recover

The private SQLite file commits one completed input shard at a time. A stopped shard rolls back. Repeat the same command on identical files in the same order. Changed file hashes or settings require a new directory. Keep a private backup outside a temporary Colab runtime. Do not copy a database mid-run. Use summary.json only after successful completion. Outputs are replaced individually on replay.

* summary.json records file digests in manifest order, issue counts, language, predicted tactic, model and confidence summaries. Low is below 0.5, medium is below 0.8, high is at least 0.8. Flag counts overlap. Structural validity does not imply semantic correctness. No gold produces null scores. Confidence is self-reported, not calibrated.
* Agreement includes only valid unique Gemini/Mistral pairs without known context conflicts. Missing context permits an ID-only match. Verify it separately. Confusion entries give Gemini label, Mistral label and count. Cohen’s kappa is null for an undefined denominator. No pairs means no agreement estimate. Shared biases and assignment differences matter. Never compare models using unpaired accuracy alone.
* reconcile.jsonl separates ledger IDs without structurally valid output, valid IDs missing from the ledger, and failures without any valid output across supplied lanes. Rows can occur in multiple categories. Missing shards and partial history can explain discrepancies. Inspect original files and run backups first. Never feed these lists directly to retry or ledger-writing code.
* review.jsonl ranks disagreements first, then malformed or missing confidence, then lower confidence. References use zero-based input number and one-based record number. eligible-for-review.jsonl requires two agreeing, high-confidence, unflagged training rows. It preserves separate lanes and contains no passage text. Review rights, source identity and labels before use. No permission is inferred.

## Frozen fine-tuning design

Use experiment-plan.json to identify a run. Before any training, independently approve the underlying sources and lock immutable checkpoint, tokenizer, environment, source groups, language mix, code revision and reference labels. Freeze source-disjoint train, validation and final test groups before filtering. Assign all copies and translations of a document to the same partition. Exclude malformed and leaking records in every arm.

Run each provider separately with seeds 17, 38 and 91. Compare an unchanged checkpoint, a random equal-size eligible baseline drawn before confidence and agreement filtering, and the reviewed high-confidence agreement subset. Match by language and tactic. Stop if a matched comparison cannot be formed. Use the same classifier head, token limit 256, batch 16, AdamW at 0.00002, three epochs and validation macro F1 checkpoint selection. Log actual hyperparameters and hashes. Evaluate once on untouched independent gold with 14-class macro F1, fixed zero handling, per-language and per-tactic support, calibration and source-group paired bootstrap intervals. Include rejection rates and minority-class losses. Do not promote a candidate from this pilot. This is a design, with no measured gain claimed.

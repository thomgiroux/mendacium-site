# Sentinel v0.2 evaluation protocol

Freeze this protocol before scoring the final split. Use the pinned Congress train
and test files from Sentinel v0.1. This is chunk-level multi-label agreement on
five exact shared labels. Rows labeled none are benign controls. Other rows
remain in scope only if they contain a shared label.

- Reserve Congress granules by the first eight SHA-256 hex digits modulo five.
  Bucket 0 is development, bucket 1 is the final test, and buckets 2–4 supply
  training. Drop training texts that duplicate reserved texts after case and
  whitespace normalization. Use the official test file for development and
  final. No final labels for threshold selection, model selection, or prompts.
- The v0.1 public model is eligible only on development. It may have seen final
  source granules. It cannot supply a clean final baseline.
- Compare the fitted browser model with open-weight NLI and sentence embeddings
  on a fixed development subset of 60 rows, ordered by hashes of row IDs.
  Tune candidate thresholds on development only. Do not interpret those
  development results as independent estimates.
- For the shipped experiment, choose a shared threshold that maximizes
  development recall at precision ≥ 0.70, if feasible. Otherwise maximize
  development micro F1. Freeze the selected model and threshold before final.
- Report micro precision, recall, F1, benign chunk false-positive rate, and
  warm per-item p50/p95 inference time. Distinguish candidate flags from reviewed
  findings and preserve abstention. Aim for ≥ 0.70 precision and recall.
- Public dataset labels are proxies, not adjudicated ground truth. Do not use
  indexed evidence examples as few-shot prompts or calibration inputs in the
  final evaluation. English results do not validate other languages. English
  models must abstain outside their supported language. Any multilingual
  comparison against machine annotations is exploratory and cannot by itself
  justify enabling multilingual detection.

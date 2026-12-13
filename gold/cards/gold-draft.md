---
language:
- en
task_categories:
- text-classification
pretty_name: Mendacium Gold v0.1
---

# Mendacium Gold v0.1 — draft for human approval

**Status: review candidate.** Split packets are held locally. No human labels, release approval, efficacy estimates, or Sentinel retraining are reported. The v0.1 target is 1,000 adjudicated English passages with equal benign and positive counts within each split.

## Sources and reuse

The pilot pool is drawn from the original English text of U.S. presidential proclamations and executive orders in the Federal Register. GovInfo supplies the signed instrument text. Each passage carries the original URL and publication identifier, byte locator, source and text SHA-256 digests, and archived rights evidence. The proposed U.S. public-domain basis is 17 USC §§ 101 and 105(a), applied to official government-authored text. The review procedure checks each excerpt for third-party material. The final licensing metadata and any terms for human-created annotations require separate approval. [GovInfo copyright policy](https://www.govinfo.gov/about/policies#copyright)

## Uses and limitations

The task is evidence-grounded annotation of observable influence tactics within official U.S. executive prose. The pool is unsuitable for prevalence estimates, broad population claims, or attributing intent. Split assignments are blocked by source publication year. Source texts are public and prior exposure in model training is possible. Preserve held-out labels for stewarded evaluation. See the methodology for sampling, adjudication, and reporting.

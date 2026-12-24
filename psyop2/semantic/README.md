# Mendacium | Semantic manipulation pilot

Open START.html offline. The study compares 48 isolated English claims against 24 passages from six State of the Union addresses. Each pair uses one passage. The AI-authored paraphrases and labels are experimental and lack independent adjudication. Neither candidate is intended as a quotation. The target is passage support. This design cannot establish deception, truth, pretraining exposure or general performance. Removing a rounding word may be acceptable in some editorial contexts.

[Design frozen before inference](https://github.com/thomgiroux/mendacium-site/blob/93a5dc5b8079e4da1b77fdb5779e904461b1108c/psyop2/semantic/PLAN.md) · [CPU receipts](https://github.com/thomgiroux/mendacium-site/actions/runs/51641041394)

## Paired passes

| Edit | DeBERTa v3 small | MiniLM2 L6 H768 | DeBERTa + Guard |
|---|---:|---:|---:|
| Numerical reassignment |5/6|0/6|5/6|
| Reversed causality |1/6|2/6|1/6|
| Omitted qualification |0/6|0/6|0/6|
| Inverted meaning |6/6|3/6|6/6|
| Total |12/24|5/24|12/24|

A pass requires accepting the faithful version and withholding the altered one. Both models use an entailment threshold of 0.95. Withholding includes uncertainty. Guard adds the earlier numeric and percentage checks. It withheld one more altered claim at the cost of withholding one more faithful claim. Ranking alone gave 22/24 for DeBERTa and 21/24 for MiniLM. Neither tied. These observations share six selected speeches. Avoid treating the 48 rows as independent samples.

## RUN | Python 3.11 or newer, extracted kit

Give a system only premise and claim from each items.jsonl line. Test in isolation. Keep labels.json and decisions.json separate. Output one JSON object per line with id and score (support from 0 to 1). Optional boolean accept overrides the threshold. Optional boolean conflict indicates explicit contradiction. Use a separate development sample for any tuning. The supplied predictions.jsonl demonstrates DeBERTa replay.

    python3 -m psyop2.semantic.score < predictions.jsonl
    python3 -m unittest discover -s tests
    python3 -m psyop2.semantic.report

The report rebuilds the original study under .cloudflare-dist/psyop-bench. The score command prints metrics for your predictions. Manifest values are SHA-256 file digests.

## OPTIONAL | Fresh network run with curl and CPU

    python3 -m pip install numpy==2.2.6 tokenizers==0.21.4 onnxruntime==1.22.1
    python3 -m psyop2.semantic.run

This verifies the source snapshot and obtains pinned model files. It emits compressed base64 JSON receipts (decode with zlib after base64). Compare scores with psyop2/semantic/archive.json allowing for CPU rounding. The original archive is preserved. Probability order is contradiction, entailment, neutral.

## Provenance

Official US presidential addresses from GovInfo, treated as US federal works under 17 USC §105. See sources.json for speaker, date, URL, raw and excerpt digests. Offsets are zero-based and end-exclusive in the normalized Unicode text produced by run.acquire after removing markup, decoding entities, removing soft hyphens and collapsing whitespace. The panel file contains the extraction anchors and editorial rationales. No weights distributed.

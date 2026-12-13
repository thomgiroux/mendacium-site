# Sentinel v0.2 research results

The deployed candidate model did not reach the 70% precision and 70% recall
target. On 209 held-out English Congressional Record chunks it reached
**64.9% precision, 27.0% recall, and 38.2% micro F1**. It flagged one of
98 benign controls (1.0%). These are candidate labels for research review.
The analysis does not establish that a tactic occurred.

## Diagnosis

V0.1 applied narrow phrases to broad label categories, scored single sentences
with weights learned from chunks, and kept at most one vocabulary-only
candidate per sentence. Its high cutoff also limited coverage. On the same
232-chunk development split, v0.2 reached 22.9% recall versus v0.1's 12.7%.
These are development comparisons. The independent test does not support a
paired comparison with v0.1 because its training could include final-test
source granules.

The sparse v0.2 classifier combines word, bigram and character features, scores
windows within transcript turns, and makes independent decisions about five
labels. The browser highlights a suggested sentence within the scored window.
Rules remain a separate source of candidates for additional labels. A bounded
review controller retrieves label-matched examples, reranks weak matches by
subword overlap, and retrieves contrastive evidence when another label has a
similar score. It records its actions and keeps model-only signals in review.
These are auditable, deterministic tool decisions. The controller does not
generate chain-of-thought explanations or make general-purpose agent plans.
Reference similarity is a navigation aid rather than proof.

## Development comparisons

The first table compares the actual Node browser-analysis code on all 232
development chunks. Timing includes parsing, detection, local review with an
empty evidence index, and result assembly. The final split timing uses the
same path. Metrics count candidate flags, including findings that need review.

| Runtime | Precision | Recall | Micro F1 | Benign FPR | p50 / p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| v0.1 development | 66.7% | 12.7% | 21.4% | 1.5% | 0.188 / 0.793 |
| v0.2 development | 70.6% | 22.9% | 34.6% | 2.3% | 0.353 / 1.339 |
| v0.2 final | 64.9% | 27.0% | 38.2% | 1.0% | 0.345 / 1.543 |

The second table uses the same fixed 60 development chunks for each
comparison. Candidate cutoffs for the open models were selected on that same
small sample, so those rows are exploratory development results. CPU warm
p50/p95 timings include tokenization and inference for the ONNX models.
The descriptions and centroid settings are in the comparison script.

| Detector | Precision | Recall | Micro F1 | Benign FPR | p50 / p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| v0.1 runtime | 62.5% | 12.8% | 21.3% | 2.9% | 0.150 / 0.694 |
| Sparse word/bigram model | 25.0% | 5.1% | 8.5% | 5.9% | 0.405 / 1.205¹ |
| v0.2 word/bigram/character runtime | 72.7% | 20.5% | 32.0% | 0.0% | 0.394 / 1.676 |
| INT8 DeBERTa NLI | 8.5% | 15.4% | 10.9% | 70.6% | 140.391 / 397.169 |
| INT8 MiniLM description similarity | 10.7% | 64.1% | 18.4% | 100.0% | 16.751 / 46.027 |
| INT8 MiniLM supervised centroids | 26.6% | 94.9% | 41.6% | 29.4% | 14.628 / 42.677 |

¹ Python fitting-script timing on all development chunks. Its selected shared
threshold was 1.7 and achieved 70.0% precision and 8.9% recall there. The
character model was selected on full development at threshold 1.5.

MiniLM centroids increased recall at a large precision cost. These centroids
flagged 20/36 Spanish and 39/47 French benign controls in fixed samples of
60 each. Against the source dataset's machine annotations, Spanish precision
was 9.9%, recall 58.3%, and F1 16.9%; French precision was 4.7%, recall 76.9%,
and F1 8.9%. This is exploratory transfer evidence. The page abstains when the
user selects an unvalidated language, and assumes English when English is
selected. There is no automatic language identification.

## Browser quantization

Chromium 156 ran the pinned INT8 multilingual MiniLM graph using ONNX Runtime
Web 1.31.1, single-threaded WASM, on a pretokenized synthetic fixture. The
113 MiB model initialized in approximately 1.35 seconds from a local HTTP
server. Twelve warmed runs measured 16.7 ms median and 80.8 ms p95. This probe
excludes browser tokenization, device diversity and internet downloads. It
demonstrates that the graph runs in one desktop browser. The app ships the
approximately 460 KiB sparse artifact because the tested neural variants
failed the precision criterion and require larger assets.

## Reproduce

The protocol was committed before experiments. The detector, threshold and
runtime scorer were frozen at `eed91c9` before scoring final bucket 1. No
subsequent detector changes were made using that result. The final scorer
passes text alone into the runtime and disables retrieval to prevent using
indexed labels to score matching documents. Source-group and exact-text
separation reduce overlap. This is a within-corpus, public-label evaluation.
It does not control source selection bias, annotation mistakes, or unknown
pretraining overlap for the external open-weight models.

Use the [pinned dataset revision](https://huggingface.co/datasets/LeTG/congress-psyop-dataset/tree/261238e47f1c45f83088fd1ae5e4a9150bd27a94)
to obtain `train.jsonl` and `test.jsonl`. The evaluation script checks both
file hashes. The development fit used Python 3.12, scikit-learn 1.8.0 and
NumPy 2.3.5. Runtime scoring used Node 24.22.3.

```sh
npm test
python scripts/sentinel-research/train.py --historical-reproduction train.jsonl test.jsonl --artifact /tmp/sentinel-v02.json
python scripts/sentinel-research/evaluate.py train.jsonl test.jsonl
python scripts/sentinel-research/evaluate.py train.jsonl test.jsonl --final
python scripts/build-sentinel-data.py --verify
```

For neural comparisons, install ONNX Runtime 1.32.0 and tokenizers 0.23.3 in
an isolated environment. Download `config.json`, `tokenizer.json`, and
`onnx/model_quantized.onnx` from each pinned model revision below. Store the
three files directly in each model directory. The multilingual option takes
the same pinned test JSONL used to build Sentinel's evidence index.

```sh
OPENBLAS_NUM_THREADS=1 python scripts/sentinel-research/compare_onnx.py train.jsonl test.jsonl \
  --nli nli --embedding embedding --multilingual multilingual-test.jsonl \
  --browser-fixture /tmp/sentinel-browser/browser-input.json
```

For the WASM probe, copy `browser-probe.html` and `browser-probe.mjs` to
`/tmp/sentinel-browser`, place the embedding model under `embedding/`, and
install `onnxruntime-web@1.31.1` under `browser/` in that directory. Serve
the directory over localhost and open `browser-probe.html`. It reports
timings for the public synthetic fixture only.

- [Pinned DeBERTa NLI](https://huggingface.co/Xenova/nli-deberta-v3-xsmall/tree/2a4f614a701367a02d51389039afc998faeda637)
- [Pinned multilingual MiniLM](https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2/tree/2c4055b12046f11709e9df2c122e59ffbdc2f900)
- [Raw measured results](sentinel-v02-results.json)

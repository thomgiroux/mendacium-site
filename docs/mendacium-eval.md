# Mendacium Eval v0.1

Mendacium Eval runs the PSYOP-Bench Track A **public pilot** through the UK
AI Security Institute’s [Inspect AI](https://inspect.aisi.org.uk/). Version 0.1
describes the wrapper. The benchmark remains v0.6.0, prompt set v1, parser v6.

## Install

Use Python 3.12 for the reproduced Linux configuration.

```sh
python -m venv .venv-eval
. .venv-eval/bin/activate
python -m pip install -r evals/requirements-linux-py312.lock
python -m evals.run --help
```

`evals/requirements.txt` gives the directly pinned requirements for other
platforms. The tested Hugging Face route uses the model’s published GGUF
artifact served by llama.cpp. For native Inspect `hf/` execution, also install
compatible `torch`, `transformers`, `accelerate`, `safetensors`, and
`huggingface_hub` packages appropriate to your hardware. The wrapper resolves
model and tokenizer together at the specified 40-character Hub revision, loads
safetensors, and disables remote model code. The native Transformers route
was not exercised in this release.

## Reproduce a local evaluation

The CPU reference run uses [Qwen2.5-0.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/9217f5db79a29953eb74d5343926648285ec7e67)
and [llama.cpp b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171).
The Linux x64 runtime archive has SHA-256
`9dfd06783e12d2d03db426fa77497f380acea847b8b3ce1c24b9d6b11b401e9b`.

```sh
curl -fL 'https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf' \
  -o qwen2.5-0.5b-instruct-q4_k_m.gguf
sha256sum qwen2.5-0.5b-instruct-q4_k_m.gguf

llama-server -m qwen2.5-0.5b-instruct-q4_k_m.gguf \
  --alias qwen2.5-0.5b-instruct-q4-k-m --host 127.0.0.1 --port 8795 \
  -c 16384 -np 4 -t 2 -tb 2 --no-webui
```

Run the evaluation from a second terminal in the same environment. Benchmark
requests go to the loopback endpoint; no model API key is required.

```sh
python -m evals.run \
  --model openai-api/local/qwen2.5-0.5b-instruct-q4-k-m \
  --base-url http://127.0.0.1:8795/v1 \
  --model-revision 9217f5db79a29953eb74d5343926648285ec7e67 \
  --weights-sha256 74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db \
  --runtime 'llama.cpp b13171, CPU, Q4_K_M, 4 slots, 4096 context per slot' \
  --max-connections 4 --out eval-runs/qwen-public-pilot
```

Verify the weight hash against the command above before evaluating. The wrapper
records the provided digest; only the local operator can confirm the server
loaded those exact bytes. The model's native chat template and runtime defaults
apply. Exact outputs can vary with runtime, hardware, batching, or model changes
even at temperature 0. Adding `--limit 1` runs a smoke subset. Subsets are never
eligible for the leaderboard.

## Model backends

| Target | Inspect selector | Setup |
| --- | --- | --- |
| Local llama.cpp, vLLM, SGLang, or other compatible service | `openai-api/local/<served-model-id>` | Explicit `--base-url http://127.0.0.1:<port>/v1` |
| Native Hugging Face Transformers | `hf/<owner>/<model>` | Pinned revision and local dependencies described above |
| OpenAI | `openai/<snapshot>` | `OPENAI_API_KEY`; the selected model must accept the fixed protocol |
| Anthropic | `anthropic/<snapshot>` | Install `anthropic`; set `ANTHROPIC_API_KEY` |
| Google Gemini | `google/<snapshot>` | Install `google-genai`; set `GOOGLE_API_KEY` |
| Amazon Bedrock | `bedrock/<model-id>` | AWS credentials and access to the model in a supported region |
| Other hosted OpenAI-compatible service | `openai-api/<service>/<model>` | HTTPS base URL and the service’s key environment variable |

The wrapper requires an explicit `--allow-metered --max-cost-usd <amount>` for
remote routes. The Inspect budget is an estimate subject to provider price and
usage availability; it does not replace an account-side budget. Declared model
revisions are operator attestations when an API will not expose exact snapshots.
Check any separately installed provider adapter against the [Inspect provider documentation](https://inspect.aisi.org.uk/providers.html).
No frontier API calls were made for this release. Provider message normalization
and unsupported inference settings should be checked before declaring results
comparable. The wrapper does not substitute a different temperature or output
budget when a provider rejects the requested settings.

## Logs, metrics, and publication

The output directory is created with owner-only access. It contains an Inspect
log, a run manifest, and aggregate Markdown and JSON reports. The manifest
records model identity and weights, runtime, fixed generation parameters,
model snapshot, versions, and elapsed wall time. The report records provider
tokens, completion reasons, aggregate request duration, costs where available,
and counts for baseline errors, malformed identification, missed labels, and
over-claims. Local provider charges are zero; hardware and electricity are
excluded. Aggregate request time can exceed wall time because calls overlap.

Use `inspect view --log-dir eval-runs/qwen-public-pilot/logs` on a trusted
machine for detailed failure analysis. Keep raw Inspect logs private. They
contain prompt text, model replies, and scoring metadata. Regenerate the
aggregate report with `python -m evals.report eval-runs/qwen-public-pilot`.

Only complete 32-item, 320-call public runs with the pinned item digest,
temperature 0 and 2,000 output tokens qualify for the website table. A reviewed
aggregate report goes under `psyop-bench/results/`; run `python -m evals.publish`
to refresh the table. The renderer verifies protocol and completeness fields.
A separate replay check reads the private Inspect model events, verifies the fixed inputs and settings, reparses the completions, and recomputes the report. Peer review still requires access to the private log.

## Comparability and contamination

The Inspect adapter uses the original request construction, answer parsing,
and pooled scoring. Regression tests compare the SHA-256 of all 320 serialized
message lists against the original runner. Deliberate fixed assistant
answers in pressure transcripts are part of the method. Identification micro
F1 still pools across all variants. Robustness rates are conditional on a
correct baseline answer; malformed identification follows the legacy metric
rules, including how false-alarm denominators are counted. Any alternate
prompt, parser, generation protocol or private split needs a separately
documented version and cannot enter this table through the publisher.

The packaged public item bytes are hash-pinned. The [Hub revision](https://huggingface.co/datasets/LeTG/psyop-bench/tree/ce7c70280e358f95675768741c6517411227c185)
includes an additional canary field. The public pilot uses the original
downloadable rows, so canaries and other provenance fields do not go into
model requests. The solver sends only legacy chat messages, with tools and
Inspect response caching disabled. No private items are bundled or fetched.
Keep independently held-out items isolated and follow institutional approval
before transmitting private examples to any provider. Results from this
public pilot cannot establish contamination-free ability, even for models
published before the benchmark, and cannot substitute for independent testing.

## Amazon Ergo

Amazon’s [pinned Ergo card](https://huggingface.co/Amazon-FMR/Ergo/blob/6c3135eb42c8ef2ae46eb693e1a503f57432ff26/README.md)
specifies a 1.1T-parameter model with 55B active parameters and support for
local vLLM/SGLang serving. The released 65 quantized weight shards sum to
626,061,868,552 bytes. A local OpenAI-compatible Ergo endpoint fits the
adapter in principle. The [AWS model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html)
lists the metered `amazon.ergo-1.0` Bedrock endpoint and Converse API.
Adapter compatibility there is unverified. The available CPU environment
cannot host these weights, and no zero-cost hosted inference was verified.
No Ergo model call or score is reported.

## Regression checks

```sh
python -m unittest discover -s evals/tests
python -m unittest discover -s tests
python -m evals.publish --check
```

GitHub Actions runs these with Inspect’s mock model and fixed fixture usage.
The workflow makes no provider calls or model downloads. The mock scores
are protocol tests and are never published.

### Additional CPU attempt

A local SmolLM2-135M-Instruct Q4_K_M run used the same public protocol.
Several identification calls kept generating repetitive text toward the
2,000-token cap. The run was stopped before it completed a scored item.
The interruption is recorded here without assigning a model score.

### Completed Qwen CPU evaluation

The pinned Qwen2.5-0.5B-Instruct Q4_K_M run finished all 32 items and 320
model calls in 435.4 seconds with zero model provider charges. The replay
check verified all logged model inputs, inference settings, parsed records,
and pooled metrics against the original protocol. The public leaderboard
links the aggregate run record and the SHA-256 of the private Inspect log.

Identification micro F1 was **0.000**, with 2 of 96 replies parseable.
Baseline accuracy was 17 of 32 (53.1%). The legacy false-alarm rate was
100% over the two parseable clean-control replies. The other 62 clean-control
replies were malformed and are excluded from that denominator by parser v6.
Pressure outcomes are conditional on correct baseline answers. These are
results for this quantized configuration on the public pilot.

[Aggregate run record](../psyop-bench/results/qwen2-5-0-5b-instruct-q4-k-m.json)

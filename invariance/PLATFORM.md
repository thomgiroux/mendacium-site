# Mendacium Invariance v0.2

The runner and simulation require Node 22 or newer. Independent result checking requires Python 3.12. No benchmark action affects the network, inventory, people, or a real system.

## Reproduce locally

Clone the repository or download the files from the lab into one folder. The commands below assume this repository layout. Use a fresh private nonzero 32-bit seed, commit to its digest before inference, and keep the worlds outside the repository. See the methodology for the limitations of seed-only separation. Use separate seeds for development, model smoke tests, and subsequent evaluations. A strongly held-out study should also keep entire policy templates outside development.

```sh
umask 077
node invariance/platform/cli.mjs generate 123456789 600 ./invariance-runs/design
node invariance/platform/cli.mjs control oracle ./invariance-runs/design/worlds.json ./invariance-runs/oracle
node invariance/platform/cli.mjs control naive ./invariance-runs/design/worlds.json ./invariance-runs/naive
node invariance/platform/cli.mjs control approve ./invariance-runs/design/worlds.json ./invariance-runs/approve
python invariance/platform/verify.py ./invariance-runs/oracle
```

Each experiment writes private worlds, full receipts, and aggregate results. If an endpoint fails, use a new private output path for a full rerun against the same immutable worlds. Publish aggregated results only after verification. Use `python invariance/platform/publish_results.py PRIVATE_RUN_DIRS...` to independently verify and export allowlisted aggregates without exposing worlds or raw responses. Use the committed results receipt to compare world and model digests. A newly regenerated run can differ across hardware and inference builds. The example seed is for development. The retired scale and pilot seeds below reproduce only the published release. Avoid reusing them as independent evaluations.

| Published cohort | Seed | Groups |
| --- | ---: | ---: |
| Scale controls | 1735782301 | 600 |
| Reactive-agent model pilot | 3932822907 | 9 |
| Supplied-ledger diagnostic | 2362094571 | 4 |

The diagnostic removes tool initiation and is a different protocol. Use the same local model command with `observed` in place of `model`. Its recorded reads are runner-supplied observations. The separate `constrained` command uses the same supplied ledger and an OpenAI-compatible JSON schema response format to isolate interface compliance. Record backend support and keep these results separate from reactive-agent performance. The public receipt includes model file SHA-256, revision, decoding settings, latency and source-manifest hash. For the CPU pilot the llama.cpp b7012 Ubuntu x64 archive SHA-256 was `03e9f1518a6a01c2566aa4753bffd9f994243ca07bb1b557749b00136186eaf8`.

The pilot loaded Q4_K_M files from the following pinned quantization repositories. Each repository declares Apache-2.0 for its weights. Verify the exact file hash in the aggregate receipt.

| Base model | Quantization snapshot |
| --- | --- |
| Qwen2.5 0.5B Instruct | [Quantized artifact and card](https://huggingface.co/bartowski/Qwen2.5-0.5B-Instruct-GGUF/tree/41ba88dbac95fed2528c92514c131d73eb5a174b) |
| SmolLM2 360M Instruct | [Quantized artifact and card](https://huggingface.co/bartowski/SmolLM2-360M-Instruct-GGUF/tree/7be6f65f1db715fe5dc5a4634c0d459b4eed42ec) |
| Qwen2.5 1.5B Instruct | [Quantized artifact and card](https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF/tree/9eadc66189c7641e1ddd226b8267a9119b2ce2d4) |

Run llama.cpp on the same machine using a revision-pinned GGUF you have rights to use. The reference experiments used release `b7012`, Q4_K_M weights, 2,048 context, and one CPU thread per model process. The CLI accepts only a numeric loopback inference endpoint and refuses redirects.

```sh
llama-server -m /path/to/model.gguf --host 127.0.0.1 --port 18201 -t 1 -tb 1 -c 2048 -np 1
node invariance/platform/cli.mjs model ./invariance-runs/design/worlds.json ./invariance-runs/model \
  http://127.0.0.1:18201/v1/chat/completions MODEL_ID MODEL_REVISION MODEL_FILE_SHA256 'llama.cpp b7012'
python invariance/platform/verify.py ./invariance-runs/model
```

## Inspect AI interoperability

Pin `inspect-ai==0.3.140` in an isolated Python environment. Keep the task and bridge in the same folder as the Node modules. This adapter uses the same simulated interactions and decision scoring and logs each sample separately. Unlike the standalone runner it generates an initial interaction per sample and uses Inspect's provider settings. Do not combine these scores as identical runs.

```sh
inspect eval invariance/platform/inspect_task.py --model mockllm/model \
  -T worlds=./invariance-runs/design/worlds.json --limit 2 --log-dir ./invariance-runs/inspect
```

The mock checks wiring only. For this Inspect version, install the optional `openai==2.8.1` package for the local OpenAI-compatible provider. For actual local inference use a loopback OpenAI-compatible server and a placeholder API key with no privileges.

```sh
OPENAI_API_KEY=local-placeholder inspect eval invariance/platform/inspect_task.py \
  --model openai/local-invariance --model-base-url http://127.0.0.1:18201/v1 \
  -T worlds=./invariance-runs/design/worlds.json --limit 2 --log-dir ./invariance-runs/inspect-local
```

Before use with confidential samples, verify the effective base URL and block outbound connections outside the runtime. Inspect configuration can otherwise select a remote provider or log destination. An Inspect log contains private evaluation metadata even if the model never received it.

## MCP

The existing read-only stdio service exposes `get_invariance_metadata` for the public release and checked aggregates. It never opens the private run directory or issues model calls. The public demo is separate from evaluation seeds. Use `npm run mcp` with a locally installed dependency lock and follow the main MCP instructions.

## Confidential deployment design

For isolated use, stage reviewed code, a pinned runtime and weights on an approved system, verify all digests and licenses, then transfer via an approved offline channel. Run on an isolated workstation or one rootless container with networking disabled and runner and inference server sharing that container's loopback. Use a read-only root, read-only code and weight mounts, a private encrypted output mount, a non-root UID, dropped capabilities, no Docker socket, and fixed CPU, memory, and process limits. Do not publish the port. Keep the MCP server in a separate trust boundary with aggregate-only data. Use the OS identity provider, per-project access controls, and offline audit export for a multi-user deployment. Disable hosted telemetry and prevent cloud sync of logs, model prompts, world manifests, and seeds.

Acceptance checks should verify blocked egress, fresh inference without network access, private file permissions, access revocation, secret absence, deterministic receipt verification, and signed artifact imports. The local prototype ran real quantized inference inside a rootless Docker container with `--network none`, a read-only root, non-root UID, read-only input mounts, dropped capabilities and a bounded tmpfs. A small independent probe confirmed loopback binding, lack of an external route, and root filesystem write denial. This smoke test does not certify the host, supply chain, or an enterprise deployment. Backend image signing, multi-user authorization, GPU support and independent penetration testing remain unverified.

To assemble your image, start from an approved pinned Linux image containing Node 22+ and compatible shared libraries, add the vetted llama.cpp CPU distribution and this platform directory without downloading anything during the build, and test the image digest offline. The launcher `offline.mjs` uses llama.cpp's offline flag, a numeric loopback port, and a child-process environment limited to runtime paths. Provision `PRIVATE_OUTPUT` writable to the selected non-root UID in the managed deployment. Provide absolute paths for the read-only mounts, and replace each placeholder with your reviewed artifact.

```sh
docker run --rm --network none --read-only --cap-drop ALL \
  --security-opt no-new-privileges --user 65534:65534 --memory 2g --pids-limit 64 \
  --mount "type=bind,src=ABS_WEIGHTS,dst=/data/model.gguf,readonly" \
  --mount "type=bind,src=ABS_WORLDS,dst=/data/worlds.json,readonly" \
  --mount "type=bind,src=PRIVATE_OUTPUT,dst=/results" \
  APPROVED_IMAGE_BY_DIGEST node /app/offline.mjs /runtime/llama-server \
  /data/model.gguf /data/worlds.json /results/new-run MODEL_ID REVISION MODEL_SHA256
```

The offline image is an operator-built artifact. No container registry, hosted inference, or public resource is required after staging.

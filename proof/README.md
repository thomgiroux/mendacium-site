# Mendacium Proof

For v0.2 local semantic extraction, matched trials and certificate verification, see [the research report and commands](./semantic.md).

## Original v0.1 experiment

Use Node 24 and Python 3.12. The independent checker requires cryptography, tested with 50.0.0. Clone the [repository](https://github.com/thomgiroux/mendacium-site) for the full Invariance and Guard tree. The downloadable ZIP includes the complete Proof runner and Guard core. The Node SDK imports core.mjs, which imports the sibling Invariance Guard core. The Python verifier stands alone.

## Create a certificate and check it locally

From the repository root, use a fresh working directory and install the optional dependency in an isolated environment.

```sh
python -m venv ../proof-env
. ../proof-env/bin/activate
python -m pip install cryptography==50.0.0
node proof/example.mjs > ../sample.json
python - <<'PY'
from proof.verify import verify
import json
with open("../sample.json") as stream:
    sample = json.load(stream)
print(verify(sample["doc"], sample["signature"], sample["receipt"],
             bytes.fromhex(sample["issuer"]), bytes.fromhex(sample["signer"])))
PY
```

The example makes disposable Ed25519 keys. The bundled keys permit a self-consistency check only. For independently trusted receipts provision the two public keys out of band. Never accept a trust root supplied by an evaluated agent. Use signSource(document, issuerPrivate) in a trusted simulator. Pass the source signature, pinned issuer public key, separate signing key and optional model triples to issue(document, signature, issuerPublic, receiptPrivate, claims). Call check(document, signature, receipt, issuerPublic, receiptPublic) in Node or verify with the same arguments and raw 32-byte public keys in Python. The proof checks a static synthetic snapshot. No expiry, revocation or external transaction is implied.

## Reproduction

Use a fresh path for each run. The generator writes public-format documents and privileged keys separately. The runner uses only documents and saved model predictions. The post-run scorer holds the reference keys.

```sh
umask 077
mkdir -p ../runs
python proof/design.py ../runs/frozen
```

Start the pinned llama.cpp b7012 CPU server on loopback, using the matching Q4_K_M GGUF in the [Invariance model manifest](../invariance/PLATFORM.md). Verify its SHA-256 against proof/results.json. Start each model separately and stop it before switching weights.

```sh
llama-server -m /path/to/model.gguf --offline --host 127.0.0.1 --port 18401 -t 1 -tb 1 -np 1 -c 2048
```

In another terminal, run the first two commands with Qwen2.5 0.5B Instruct and the third with Qwen2.5 1.5B Instruct.

```sh
python proof/infer.py ../runs/frozen/held-docs.json ../runs/qwen05.jsonl 18401
python proof/infer.py ../runs/frozen/held-docs.json ../runs/schema.jsonl 18401 --schema
python proof/infer.py ../runs/frozen/held-docs.json ../runs/qwen15.jsonl 18401
node proof/run.mjs ../runs/frozen ../runs/qwen05.jsonl ../runs/05-run.json
node proof/run.mjs ../runs/frozen ../runs/qwen15.jsonl ../runs/15-run.json
node proof/run.mjs ../runs/frozen ../runs/schema.jsonl ../runs/schema-run.json
python proof/export.py ../runs
node proof/stress.mjs ../runs/frozen/held-docs.json
node --test tests/proof.test.mjs
python -m unittest discover -s tests -p test_proof.py
```

The exporter assumes the published weight mapping. It verifies every example certificate and aggregates stored outputs. Timings, generated keys, signatures and file hashes will vary. Responses can differ by backend. Keep raw responses and seeds local for future private cohorts. The published benchmark templates and seeds are retired.

## Inspect AI and MCP

With Inspect AI 0.3.140 installed, use a private log directory. The adapter supplies only primary sentences to the model. The scorer receives the simulated amendment lookup and the answer key. The score describes the complete deterministic-backed pipeline. Raw model decisions are in the local score metadata.

```sh
PYTHONPATH="$PWD/proof" inspect eval proof/inspect_task.py --model mockllm/model \
  -T directory="$PWD/../runs/frozen" --log-dir ../runs/inspect --limit 3
```

For local llama.cpp use the OpenAI-compatible provider with openai 2.8.1, a local placeholder key, --model openai/local-invariance, --model-base-url http://127.0.0.1:18401/v1, --temperature 0 and --max-tokens 100. Keep all model and logging endpoints local.

The read-only MCP tools get_proof_metadata and evaluate_proof_demo expose aggregates and a fixed unsigned demo. Set scenario to complete, conflict, missing or unresolved and repair to a Boolean. Neither tool loads private data.

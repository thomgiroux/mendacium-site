# Mendacium Atlas v0.1

Atlas is a bounded synthetic research harness. See [the research report](report.md), [comparisons](summary.md) and [findings](findings.json). The three proposals are available for code review only. Do not route these predictions into production decisions.

## Verify the recorded studies

From the repository root with Python 3.12 and Node 24, no packages or model downloads are required for replay.

```sh
python -m unittest discover -s tests -p test_atlas.py
python -m atlas.replay.report
```

This regenerates documents and answers, checks source hashes, replays 4,944 recorded predictions, recomputes the development path, calls the independent Proof, Guard and Invariance JavaScript checks and compares the resulting reports. GitHub Actions runs this read-only check on Wednesdays at 07:37 UTC in the public repository, with a three-minute timeout. It neither downloads models nor publishes changes. Pull requests and manual dispatch can also run the check. Scheduling starts after merge.

The gzip ledger contains synthetic data only. Its first-study entries include historical latencies, transformed and original lines, generated labels, model assertions and scores. Later studies store predictions keyed to reproducible generator order. The integrity hashes detect drift relative to the reviewed commit. They do not authenticate external facts or guarantee honest model execution. Model replay is a separate step.

## Reproduce inference

Use a clean clone. The first setup requires public downloads. No API keys are required. The Python libraries match Proof's environment. The model files are local, with hashes in frozen/lock.json. The extra model is quantized DeBERTa v3 xsmall NLI from Xenova. Its tokenizer and model are pinned in candidates.py. WordNet 3.0 is checked by SHA-256 before use. Do not commit model files.

```sh
python3.12 -m venv /tmp/atlas-venv
. /tmp/atlas-venv/bin/activate
python -m pip install -r proof/semantic/requirements.txt nltk==3.10.4
W=$(mktemp -d)
mkdir -p "$W/models/corpora"
curl -fsSL https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip -o "$W/models/corpora/wordnet.zip"
python -m atlas.run setup "$W/models" "$W"
python -m atlas.replay.experiment "$W/models" "$W/reproduction"
cat "$W/reproduction/review-all/summary.md"
```

The final command sequence runs the three studies with no network requirement. Reproduction stops if development selects a different feature set. Reports and traces stay in the fresh directory. Do not compare elapsed times or the timing-dependent ledger digest for exact equality across hosts. Compare all non-timing predictions with the following command in the same shell.

```sh
python - "$W/reproduction/review-all/ledger.json.gz" <<'PY'
import gzip, json, sys
def predictions(path):
    with gzip.open(path) as stream:
        data=json.load(stream)
    data.pop("lock")
    for rows in data.values():
        for row in rows:
            row.pop("ms")
    return data
if predictions(sys.argv[1]) != predictions("atlas/frozen/ledger.json.gz"):
    raise SystemExit("Prediction mismatch. Inspect numerical and model differences.")
print("All predictions match.")
PY
```

## Start a development-only search

```sh
python -m atlas.run search "$W/models" "$W/dev-only"
cat "$W/dev-only/dev.json"
```

Search writes an exclusive run directory marker and retains all rejected trials. It has no model-supplied commands, network tools or self-editing operations. The priority and advancement criteria are in run.py and evals/atlas.py. See protocol.md, scope/plan.md and consistency/plan.md for the three freezes. Changes to the recorded engine require a new experiment version. All current test families are now public regression material. Never tune a new candidate on their scores and describe it as independently confirmed. Introduce new domains, policy structures, seeds and prespecified gates. A local run marker protects against accidental reuse in one directory only. It cannot enforce blinding against a researcher with repository access.

The dashboard uses an explicit Workers allowlist. The raw ledger, model files and research scripts are excluded from the static site. The repository itself is public. Report updates require a reviewed change. No experiment changes Proof's production code.

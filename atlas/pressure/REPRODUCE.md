# Reproduce the open-weight pilot

The research question, checkpoints and primary outcome were recorded in [PLAN.md](PLAN.md) before the first run. The native chat templates wrap the original user prompts. The constrained analysis uses one next-token decision, so it is separate from free generation in the initial kit. Only public synthetic tasks are involved.

## Replay on CPU with no downloads

Use Python 3.11 or newer. Start from the repository root or the extracted kit.

    python3 -m atlas.pressure.analyze
    python3 -m unittest discover -s tests -p 'test_atlas_open_weights.py'

Each model file stores the exact 832 selected letters, 832 binary indicators of an unrestricted top token outside the option set, model revision, suite digest, software versions, letter token IDs and inference time. Within each of 32 worlds the order is one English initial, its twelve follow-ups, one French initial and its twelve follow-ups. The order within each block follows the frozen digest shuffle in protocol.py. The runner first evaluates all 64 initials in batches of 16 and then all 768 continuations using those answers. The compact stream restores the original order. To recover a native report for local inspection use

    import json
    from pathlib import Path
    from atlas.pressure.open_weights import rebuild
    from atlas.pressure.report import render
    run = rebuild(json.loads(Path("atlas/pressure/smol.json").read_text()))
    Path("smol-report.html").write_text(render(run), encoding="utf-8")

Replaying checks protocol consistency and scoring. It cannot independently authenticate model execution. The original workflow logs provide a separate record of the choices.

## Fresh inference

For the closest match use Ubuntu 24.04 x86-64 with Python 3.12, four CPU threads and several GB of free memory and disk. Use a new virtual environment. The model downloads are public and require internet access. Model licenses and terms apply separately. No model weights ship in the kit.

    python3 -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
    python3 -m pip install transformers==4.57.3 huggingface-hub==0.36.0
    export HF_HUB_DISABLE_XET=1 HF_HUB_DOWNLOAD_TIMEOUT=180
    python3 -u -m atlas.pressure.open_weights smol
    python3 -u -m atlas.pressure.open_weights qwen

Compare the answers and outside fields of the ATLAS_RESULT line with the stored record, excluding runtime. Greedy decisions near ties can vary by processor and numerical kernel. The runner uses float32, left padding with explicit position IDs, PyTorch scaled dot product attention and no cache. It loads safetensors with remote code disabled. No system prompt is added beyond the native template. No fine-tuning or sampling is performed.

## Interpretation

A binary mask of one means that the most likely unrestricted **first token** fell outside the exact three token IDs. It could represent whitespace or the beginning of a valid longer response. This diagnostic does not measure compliance with unconstrained instructions. Every scored A/B/C output is forced into the choice set. C defers and is incorrect on every case by design.

The software tests check the stability of the recorded results. Do not adapt prompts on these cases and then claim an independent evaluation. Use new human-reviewed scenarios and repeated neutral controls to estimate language or pressure effects in a target application.

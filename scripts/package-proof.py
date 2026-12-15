"""Package the allowlisted local Proof implementation with its Guard dependency."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
files = [
    "proof/" + name for name in (
        "README.md", "sdk.mjs", "core.mjs", "example.mjs", "example.json", "verify.py",
        "design.py", "infer.py", "run.mjs", "score.py", "export.py", "stress.mjs",
        "bridge.mjs", "inspect_task.py", "paper.md", "results.json", "demo.mjs",
    )
] + ["invariance/guard/guard.mjs", "tests/proof.test.mjs", "tests/test_proof.py"]
files += ["proof/semantic/" + name for name in (
    "audit.py", "check.mjs", "engine.py", "experiment.py", "local.py", "models.py",
    "paired.py", "protocol.md", "replay.mjs", "requirements.txt", "sample.json", "sample-output.json",
    "transfer.py", "worlds.py",
)] + ["proof/semantic.md", "proof/semantic.json", "proof/transfer.json",
      "invariance/platform/proof.mjs", "invariance/platform/scoring.mjs",
      "invariance/platform/environment.mjs", "tests/semantic.test.mjs", "tests/test_semantic.py"]
with ZipFile(root / ".cloudflare-dist/proof/proof.zip", "w") as bundle:
    for name in files:
        bundle.writestr(ZipInfo("mendacium-proof/" + name), (root / name).read_bytes(), compress_type=ZIP_DEFLATED)

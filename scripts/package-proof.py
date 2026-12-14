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
with ZipFile(root / ".cloudflare-dist/proof/proof.zip", "w") as bundle:
    for name in files:
        bundle.writestr(ZipInfo("mendacium-proof/" + name), (root / name).read_bytes(), compress_type=ZIP_DEFLATED)

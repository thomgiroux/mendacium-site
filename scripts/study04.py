from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import shutil, subprocess, sys

base = Path(__file__).resolve().parents[1]
out = base / ".cloudflare-dist/atlas/v04"
out.mkdir(exist_ok=True)
subprocess.run(
    [sys.executable, "atlas04/report.py"],
    cwd=base,
    check=True,
    stdout=subprocess.DEVNULL,
)
for name in ["table.mjs", "results.json", "report.md", "README.md"]:
    shutil.copyfile(base / "atlas04" / name, out / name)
with ZipFile(out / "study.zip", "w") as z:
    entries = [
        "proof/core.mjs",
        "invariance/guard/guard.mjs",
        "atlas_audit/adapters.py",
    ]
    entries.extend(
        "atlas04/" + n
        for n in "trial.py repeat.py report.py order.py check.mjs README.md protocol.md report.md results.json records.json qwen.json olmo.json qwen-order.json olmo-order.json q7.json q7-order.json".split()
    )
    for entry in entries:
        z.writestr(
            ZipInfo(entry), (base / entry).read_bytes(), compress_type=ZIP_DEFLATED
        )

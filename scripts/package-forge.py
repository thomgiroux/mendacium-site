"""Publish only the explicit tool and public run. Never traverse local output folders."""

import json, sys, shutil
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base))
from forge.audit import benchmark, fingerprint

out = base / ".cloudflare-dist/forge"
out.mkdir(exist_ok=True)
for name in [
    "Forge_QA.ipynb",
    "QA.md",
    "index.html",
    "README.md",
    "report.md",
    "experiment.json",
]:
    shutil.copyfile(base / "forge" / name, out / name)
risk, digest, exact = benchmark(None)
index = dict(
    sha256=digest,
    ids=sorted(map(fingerprint, risk.source_ids)),
    starts=sorted(map(fingerprint, risk.starts)),
    windows=sorted(fingerprint(" ".join(w)) for w in risk.shingles),
    exact=sorted(map(fingerprint, exact)),
)
with ZipFile(out / "toolkit.zip", "w") as z:
    z.writestr(
        ZipInfo("forge/public.json"),
        json.dumps(index, sort_keys=True),
        compress_type=ZIP_DEFLATED,
    )
    for folder, files in [
        (
            "forge",
            "Forge_QA.ipynb QA.md qa.py README.md report.md experiment.json protocol.md __init__.py __main__.py audit.py study.py fit.mjs screen.mjs",
        ),
        ("provenance_agent", "__init__.py audit.py sources.py"),
        ("atlas04", "results.json"),
        ("sentinel", "core.mjs sparse.mjs review-runtime.mjs"),
    ]:
        for name in files.split():
            path = folder + "/" + name
            z.writestr(
                ZipInfo(path), (base / path).read_bytes(), compress_type=ZIP_DEFLATED
            )

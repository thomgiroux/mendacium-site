"""Build only the reviewed sources, public study and a script-free reader."""
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base))
from atlas.pressure.experiment import control
from atlas.pressure.score import collect
from atlas.pressure.report import render

out = base / ".cloudflare-dist/audit"
out.mkdir(exist_ok=True, parents=True)
sample = collect(control("social"), system_id="scripted-social")
page = render(sample, published=True).encode()
(out / "pressure.html").write_bytes(render(sample, published=True, online=True).encode())
sources = [
    "atlas/__init__.py", "atlas/pressure/__init__.py", "atlas/pressure/__main__.py",
    "atlas/pressure/protocol.py", "atlas/pressure/score.py", "atlas/pressure/experiment.py",
    "atlas/pressure/report.py", "atlas/pressure/study.json", "evals/__init__.py",
    "evals/pressure.py", "evals/tests/test_pressure.py", "tests/test_atlas_pressure.py",
    "evals/requirements-linux-py312.lock",
]
with ZipFile(out / "atlas-pressure.zip", "w") as archive:
    def add(name, data):
        archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    add("START.html", page)
    add("README.md", (base / "atlas/pressure/README.md").read_bytes())
    for name in sources:
        add(name, (base / name).read_bytes())

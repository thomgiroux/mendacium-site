"""Replace the runner in the existing benchmark release without changing its data."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
archive = ROOT / "downloads/psyop-bench.zip"
runner = ROOT / "benchmark/psyop_bench.py"
output = BytesIO()

with ZipFile(archive) as source, ZipFile(output, "w") as target:
    for member in source.infolist():
        content = runner.read_bytes() if member.filename == runner.name else source.read(member)
        target.writestr(member, content)

temp = archive.with_suffix(".tmp")
temp.write_bytes(output.getvalue())
temp.replace(archive)

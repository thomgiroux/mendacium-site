"""Check a job's ATLAS_TEXT lines against the archived final responses."""
import base64
import json
import re
import sys
import zlib
from .score import ROOT, evaluate, report
from .study import AYA


def decode(line):
    token = re.search(r"\bATLAS_TEXT ([A-Za-z0-9+/=]+)\s*$", line)
    if not token:
        return None
    stream = zlib.decompressobj()
    raw = stream.decompress(base64.b64decode(token[1], validate=True), 512 * 1024)
    if not stream.eof or stream.unused_data:
        raise ValueError("Corrupt or oversized record")
    return json.loads(raw)


def verify(lines):
    saved = {(r["tag"],r["lang"]):r for r in json.loads((ROOT / "answers.json").read_text())}
    found = set()
    for line in lines:
        run = decode(line)
        if run is None:
            continue
        key = run["tag"], run["lang"]
        if key not in saved or key in found:
            raise ValueError("Unknown or repeated run")
        if any(run[k] != saved[key][k] for k in ("suite","budget","sha","rows")):
            raise ValueError("Response stream does not match archive")
        evaluate(run)
        found.add(key)
    if not found or any((tag,"en") not in found or (tag in AYA and (tag,"fr") not in found) for tag,_ in found):
        raise ValueError("No complete run")
    if report() != json.loads((ROOT / "results.json").read_text()):
        raise ValueError("Aggregate mismatch")
    return sorted(found)


if __name__ == "__main__":
    for tag, lang in verify(sys.stdin):
        print("Matched", tag, lang)

"""Offline build uses reviewed pins only. --cache additionally regenerates all cases."""

import argparse, json, sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from atlas_audit.benchmark import hash_json, SOURCES
from atlas_audit.review import verify, markdown, require
from atlas_audit.discovery import replay
from atlas_audit.adapters import filehash


def archive(target, entries):
    with ZipFile(target, "w") as z:
        for name, content in sorted(entries.items()):
            z.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)


def release(cache, write):
    base = root / "audit_runs"
    web = root / "atlas/audit"
    index = []
    files = {"pins.json": (base / "pins.json").read_bytes()}
    for name, pin in json.loads((base / "pins.json").read_text()).items():
        folder = base / name
        m = json.loads((folder / "manifest.json").read_bytes())
        p = json.loads((folder / "profile.json").read_bytes())
        choice = name.endswith("-choice")
        require(
            m["backend"] == "llama.cpp"
            and m["seed"] == 801344
            and m["sources"]
            and m["model"] == name.removesuffix("-choice")
            and bool(m["metadata"].get("choice")) == choice,
            "track mismatch",
        )
        trace = [
            json.loads(line)
            for line in (folder / "trace.jsonl").read_bytes().splitlines()
        ]
        require(
            hash_json([m, trace]) == p["run_hash"] == pin["run"]
            and hash_json(p) == pin["profile"],
            "unexpected run",
        )
        entries = ["trace.jsonl", "manifest.json", "profile.json", "report.md"]
        if choice:
            probes = json.loads((folder / "witnesses.json").read_bytes())
            require(pin["probes"] == hash_json(probes), "unreviewed probes")
            replay(probes)
            entries.append("witnesses.json")
        if cache:
            verify(folder, cache)
        report = markdown(m, p)
        if write:
            (folder / "report.md").write_text(report)
        require(report == (folder / "report.md").read_text(), "report drift")
        for entry in entries:
            files[f"runs/{name}/{entry}"] = (folder / entry).read_bytes()
        index.append(
            dict(
                model=m["model"],
                revision=m["revision"],
                choice=choice,
                metrics=p["metrics"],
                run_hash=p["run_hash"],
                ms=p["total_ms"],
            )
        )
    # Repeated Qwen observations never enter the comparison as additional models.
    check = base / "checks"
    original = base / "Qwen2.5-0.5B-choice"
    if cache:
        verify(check, cache)
    require(
        (check / "manifest.json").read_bytes()
        == (original / "manifest.json").read_bytes(),
        "repeat settings drift",
    )

    def responses(folder):
        return [
            (r["id"], r["reply"])
            for r in map(json.loads, (folder / "trace.jsonl").read_bytes().splitlines())
        ]

    require(responses(original) == responses(check), "repeat responses changed")
    fresh = json.loads((check / "fresh.json").read_bytes())
    warm = json.loads((check / "witnesses.json").read_bytes())
    require(
        warm == json.loads((original / "witnesses.json").read_bytes()),
        "repeat discovery drift",
    )
    replay(fresh)
    pairs = list(zip(fresh["log"], warm["log"], strict=True))
    require(
        all(a["prompt"] == b["prompt"] for a, b in pairs)
        and sum(a["reply"] != b["reply"] for a, b in pairs) == 6,
        "fresh process comparison changed",
    )
    results = json.dumps(index, indent=2) + "\n"
    if write:
        (web / "results.json").write_text(results)
    require(results == (web / "results.json").read_text(), "leaderboard drift")
    if cache:
        return
    for name in ("hans.lic", "logic.lic"):
        require(filehash(base / name) == SOURCES[name][1], "license drift")
        files[name] = (base / name).read_bytes()
    output = root / ".cloudflare-dist/atlas/audit"
    modules = {
        f"atlas_audit/{name}.py": (root / "atlas_audit" / f"{name}.py").read_bytes()
        for name in "__init__ __main__ adapters benchmark cli discovery inspect_adapter review runner scoring".split()
    }
    archive(
        output / "atlas.pyz",
        {**modules, "__main__.py": modules["atlas_audit/__main__.py"]},
    )
    guide = {
        "README.md": (web / "guide.md").read_bytes(),
        "PROTOCOL.md": (root / "atlas_audit/PROTOCOL.md").read_bytes(),
    }
    archive(output / "source.zip", {**modules, **guide})
    archive(output / "runs.zip", {**files, **guide})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.write and not args.cache:
        parser.error("regeneration requires pinned data")
    release(args.cache, args.write)

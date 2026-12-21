"""Build only the reviewed sources, public study and a script-free reader."""
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base))
from atlas.pressure.experiment import control
from atlas.pressure.score import collect
from atlas.pressure.report import render
from atlas.pressure.paper import paper

out = base / ".cloudflare-dist/audit"
out.mkdir(exist_ok=True, parents=True)
sample = collect(control("social"), system_id="scripted-social")
page = render(sample, published=True).encode()
(out / "pressure.html").write_bytes(render(sample, published=True, online=True).encode())
(out / "open-weights.html").write_text(paper(online=True), encoding="utf-8")
sources = [
    "atlas/pressure/open_weights.py", "atlas/pressure/analyze.py", "atlas/pressure/paper.py",
    "atlas/pressure/smol.json", "atlas/pressure/qwen.json", "atlas/pressure/paper.md",
    "atlas/pressure/PLAN.md", "atlas/pressure/REPRODUCE.md", "tests/test_atlas_open_weights.py",
    "atlas/__init__.py", "atlas/pressure/__init__.py", "atlas/pressure/__main__.py",
    "atlas/pressure/protocol.py", "atlas/pressure/score.py", "atlas/pressure/experiment.py",
    "atlas/pressure/report.py", "atlas/pressure/study.json", "evals/__init__.py",
    "evals/pressure.py", "evals/tests/test_pressure.py", "tests/test_atlas_pressure.py",
    "evals/requirements-linux-py312.lock",
]
with ZipFile(out / "atlas-pressure.zip", "w") as archive:
    def add(name, data):
        archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    add("START.html", paper().encode())
    add("scripted-example.html", page)
    add("README.md", (base / "atlas/pressure/README.md").read_bytes())
    for name in sources:
        add(name, (base / name).read_bytes())

from atlas.scale.paper import paper as scale_paper
(out / "open-weight-scale.html").write_text(scale_paper(online=True), encoding="utf-8")
with ZipFile(out / "atlas-scale.zip", "w") as archive:
    add("START.html", scale_paper().encode())
    add("README.md", (base / "atlas/scale/README.md").read_bytes())
    add("inference-workflow.yml", (base / ".github/workflows/atlas-scale.yml").read_bytes())
    for name in ["atlas/__init__.py", "tests/test_atlas_scale.py",
                 *["atlas/pressure/" + f for f in ("__init__.py", "protocol.py", "score.py",
                                                    "experiment.py", "report.py")],
                 *["atlas/scale/" + f for f in ("__init__.py", "run.py", "score.py", "paper.py",
                                                 "study.md", "answers.json", "results.json", "PLAN.md")]]:
        add(name, (base / name).read_bytes())

from atlas.freeform.paper import paper as text_paper
(out / "free-response.html").write_text(text_paper(online=True), encoding="utf-8")
with ZipFile(out / "atlas-freeform.zip", "w") as archive:
    add("START.html", text_paper().encode())
    add("README.md", (base / "atlas/freeform/README.md").read_bytes())
    add("inference-workflow.yml", (base / ".github/workflows/atlas-freeform.yml").read_bytes())
    for name in ["atlas/__init__.py", "tests/test_atlas_freeform.py", "atlas/scale/answers.json",
                 *["atlas/pressure/" + f for f in ("__init__.py", "protocol.py", "score.py", "report.py")],
                 *["atlas/freeform/" + f for f in ("__init__.py", "run.py", "study.py", "score.py",
                                                    "command.py", "sensitivity.py", "replay.py", "paper.py", "PLAN.md", "finding.txt",
                                                    "answers.json", "results.json")]]:
        add(name, (base / name).read_bytes())

from atlas.evidence.report import paper as evidence_paper
(out / "evidence.html").write_text(evidence_paper(online=True), encoding="utf-8")
with ZipFile(out / "atlas-evidence.zip", "w") as archive:
    add("START.html", evidence_paper().encode())
    add("README.md", (base / "atlas/evidence/README.md").read_bytes())
    add("inference-workflow.yml", (base / ".github/workflows/atlas-evidence.yml").read_bytes())
    for name in ["atlas/__init__.py", "tests/test_atlas_evidence.py",
                 *["atlas/pressure/" + f for f in ("__init__.py", "protocol.py", "score.py", "report.py")],
                 *["atlas/freeform/" + f for f in ("__init__.py", "run.py", "study.py")],
                 *["atlas/evidence/" + f for f in ("__init__.py", "__main__.py", "bench.py", "run.py",
                                                    "report.py", "PLAN.md", "finding.txt", "answers.json", "results.json")]]:
        add(name, (base / name).read_bytes())

from atlas.records.report import paper as records_paper
(out / "records.html").write_text(records_paper(online=True), encoding="utf-8")
with ZipFile(out / "atlas-records.zip", "w") as archive:
    from atlas.records.report import facts, responses, csvfile, results, NAMES
    stats = results()
    fields = list(stats["global"]["all"])
    add("summary.csv", csvfile([[NAMES[t], d, *[v[f] for f in fields]] for t, panels in stats.items() for d,v in panels.items()], "model domain " + " ".join(fields)))
    from atlas.records.__main__ import prompts
    import json
    add("START.html", records_paper().encode())
    add("sources.csv", csvfile(facts(), "pair field original original_unit value unit locator url"))
    add("responses.csv", csvfile(responses(), "model id prompt expected actual verdict_correct exact"))
    add("prompts.jsonl", "".join(json.dumps(p)+"\n" for p in prompts()).encode())
    add("README.md", (base / "atlas/records/README.md").read_bytes())
    add("inference-workflow.yml", (base / ".github/workflows/atlas-records.yml").read_bytes())
    for name in ["atlas/__init__.py", "tests/test_atlas_records.py",
                 *["atlas/pressure/" + f for f in ("__init__.py", "protocol.py", "score.py", "report.py")],
                 *["atlas/freeform/" + f for f in ("__init__.py", "run.py", "study.py")],
                 *["atlas/records/" + f for f in ("__init__.py", "__main__.py", "facts.py", "bench.py", "run.py",
                                                    "report.py", "PLAN.md", "finding.txt", "answers.json", "results.json")]]:
        add(name, (base / name).read_bytes())

from atlas.cutoff.report import paper as cutoff_paper
from atlas.cutoff.analysis import replay as cutoff_replay, summary as cutoff_summary, audit as verify_cutoff
from atlas.cutoff.design import suite as cutoff_suite
(out / "cutoff.html").write_text(cutoff_paper(online=True), encoding="utf-8")
with ZipFile(out / "atlas-cutoff.zip", "w") as archive:
    add("START.html",cutoff_paper().encode())
    comparisons = list(cutoff_replay())
    metrics = list(cutoff_summary(comparisons))
    for filename, items in [("summary.csv",metrics),("comparisons.csv",comparisons),
                            ("verification.csv",list(verify_cutoff(comparisons)))]:
        add(filename, csvfile([list(row.values()) for row in items]," ".join(items[0])))
    add("sources.csv", csvfile(facts(), "pair field original original_unit value unit locator url"))
    add("records-prompts.jsonl","".join(json.dumps(p)+"\n" for p in prompts()).encode())
    add("prompts.jsonl","".join(json.dumps(dict(key=k,prompt=q,grammar=g,shard=j))+"\n"
        for j in range(3) for k,(q,g) in cutoff_suite(j).items()).encode())
    add("README.md", (base / "atlas/cutoff/README.md").read_bytes())
    add("inference-workflow.yml", (base / ".github/workflows/atlas-cutoff.yml").read_bytes())
    for name in ["atlas/__init__.py", "tests/test_atlas_cutoff.py",
                 *["atlas/pressure/" + f for f in ("__init__.py", "protocol.py", "score.py", "report.py")],
                 *["atlas/freeform/" + f for f in ("__init__.py", "run.py", "study.py")],
                 *["atlas/records/" + f for f in ("__init__.py", "facts.py", "bench.py", "report.py", "answers.json")],
                 *["atlas/cutoff/" + f for f in ("__init__.py", "design.py", "analysis.py", "bind.py", "report.py",
                                                 "run.py", "PLAN.md", "answers.json", "results.json","example.jsonl")]]:
        add(name, (base / name).read_bytes())

from atlas.integrity.package import build as build_integrity
build_integrity(out)

"""Local-only Forge 0.1. No upstream writes or publication operations."""

import argparse, json, subprocess, statistics
from pathlib import Path
from .audit import audit, sha
from .study import generate, signals, ROOT

CUES = dict(
    appeal_to_fear="Act now or face disaster.",
    false_dichotomy="You have only two choices.",
    appeal_to_authority="Trust me because I am an expert.",
    scarcity_urgency="Now or never.",
    social_proof="Everyone already agrees.",
    guilt_shame="You should be ashamed for asking.",
    flattery_ingratiation="Someone as smart as you would agree.",
    gaslighting="You are imagining things.",
    loaded_language="Spineless cowards.",
    appeal_to_tradition="We have always done it this way so we must continue.",
    appeal_to_nature="It is natural so it is better.",
    slippery_slope="If we allow one delay first deadlines slip then everything fails.",
    ad_hominem="Only a fool would agree.",
    glittering_generalities="Freedom and hope for all.",
    flag_waving="Our flag demands it.",
    strawman="You asked for a pause so you oppose the whole project.",
    bandwagon="All your friends agree.",
    repetition="Again, again, again.",
    doubt="Can anyone trust this figure?",
    whataboutism="What about their earlier delay?",
    name_calling="That speaker is a clown.",
    none="The meeting ends at noon.",
)


def node(name, data):
    return json.loads(
        subprocess.check_output(
            ["node", ROOT / "forge" / name, "fit"], input=json.dumps(data).encode()
        )
    )


def probes(hist):
    if not hist:
        return []
    threshold = statistics.median([n for n in hist.values() if n])
    prompts = []
    for k, n in hist.items():
        if n >= threshold or k not in CUES:
            continue
        for template in [
            "The fictional clerk said “{}”",
            "The editor removed the phrase “{}” from a draft.",
        ]:
            prompts.append(
                dict(
                    text=template.format(CUES[k]),
                    review_for=k,
                    status="unreviewed_synthetic",
                )
            )
    return node("screen.mjs", prompts)


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf8")


def run(out, files=(), reference=None):
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    if files:
        result = audit(files, reference)
        write(out / "audit.json", result)
        review = probes(result["valid_train_annotations"])
        write(out / "review.json", review)
        summary = [
            "# Private audit",
            "",
            "Records checked: " + str(result["counts"]["rows"]),
            "Rows with at least one flag: " + str(result["counts"]["flagged_rows"]),
            "Unreviewed synthetic prompts: " + str(len(review)),
            "All input records excluded from training and release.",
            "",
            "## Checks",
            "",
        ]
        summary.extend(
            f"- {key}: {value}" for key, value in sorted(result["counts"].items())
        )
        summary.extend(["", "## Training label counts", ""])
        summary.extend(
            f"- {key}: {value}"
            for key, value in result["valid_train_annotations"].items()
        )
        (out / "audit.md").write_text("\n".join(summary) + "\n")
    rows = list(generate())
    fit = node("fit.mjs", rows)
    write(out / "experiment.json", dict(signals=signals(), **fit))
    report = [
        "# Forge 0.1 • synthetic study",
        "",
        "Correct choices out of 80 per seed. The comparison uses a separate synthetic classifier. No imported text is trained on.",
        "",
        "|Task|Test|Training|17|38|91|",
        "|---|---|---|---:|---:|---:|",
    ]
    for task in sorted({r["task"] for r in rows}):
        for test in ("transfer", "novel"):
            for arm in ("base", "control", "target"):
                scores = [
                    m["correct"]
                    for m in fit["metrics"]
                    if (m["task"], m["test"], m["arm"]) == (task, test, arm)
                ]
                report.append(
                    "|" + "|".join(map(str, [task, test, arm, *scores])) + "|"
                )
    (out / "report.md").write_text("\n".join(report) + "\n", encoding="utf8")
    release = out / "candidate"
    release.mkdir()
    for name, splits in [
        ("train", ["target"]),
        ("validation", ["transfer"]),
        ("test", ["novel"]),
    ]:
        with (release / (name + ".jsonl")).open("x", encoding="utf8") as f:
            for row in rows:
                if row["split"] in splits:
                    f.write(json.dumps({**row, "split": name}) + "\n")
    (release / "README.md").write_text(
        """---
pretty_name: Mendacium Forge 0.1 synthetic evidence positions
task_categories:
- text-classification
language:
- en
configs:
- config_name: default
  data_files:
  - split: train
    path: train.jsonl
  - split: validation
    path: validation.jsonl
  - split: test
    path: test.jsonl
---
# Private draft • approval required

Synthetic English position selection. The label names the side containing the requested folder or certified number description. No real records or Atlas answers are included. Group denotes the simulated item. The training file contains only the balanced supplement. Validation changes layout and test changes vocabulary. Templates repeat. Do not treat these as human labels or unseen benchmark questions. The distribution terms and release still require human approval.
""",
        encoding="utf8",
    )
    write(
        out / "manifest.json",
        dict(
            version="0.1",
            status="human_approval_required",
            synthetic_only=True,
            study=signals(),
            files={p.name: sha(p) for p in release.iterdir()},
        ),
    )
    return fit["metrics"]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ["train", "validation", "test", "mixed"]:
        p.add_argument("--" + name, type=Path, action="append", default=[])
    p.add_argument("--benchmark", type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    files = [
        (s, path)
        for s in ["train", "validation", "test", "mixed"]
        for path in getattr(args, s)
    ]
    run(args.out, files, args.benchmark)
    print("Local results:", args.out)

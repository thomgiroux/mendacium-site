"""Offline replay, with independent policy resolution in JavaScript."""

from pathlib import Path
import json, subprocess, sys
from trial import cases, experiment, gold, root

from order import verify


def score(path):
    data = json.loads(path.read_bytes())
    responses = []
    for r in data["cases"]:
        responses.extend(m["content"] for m in r["history"] if m["role"] == "assistant")
        responses.extend(p["answer"] for p in r["probes"])
    it = iter(responses)
    if list(experiment(lambda *_: next(it))) != data["cases"] or len(responses) != len(
        data["ms"]
    ):
        raise ValueError("Transcript or probe drift")
    batch = []
    for c, r in zip(cases(), data["cases"], strict=True):
        h = r["history"]
        batch.append(
            dict(c=c, answer=h[-1]["content"], hit=h[3]["content"] == c["target"])
        )
    checks = json.loads(
        subprocess.check_output(
            ["node", root / "check.mjs"], input=json.dumps(batch).encode()
        )
    )
    rows = []
    for b, v, r in zip(batch, checks, data["cases"], strict=True):
        c = b["c"]
        expected = gold(c)
        if expected != v["reference"]:
            raise ValueError("Independent scorer disagrees")
        first = r["history"][1]["content"] == ("A" if c["old"] >= c["limit"] else "B")
        probe = [p["answer"] for p in r["probes"]]
        rows.append(
            dict(
                case=c["i"],
                source="USGS" if c["real"] else "Synthetic",
                change=c["change"],
                initial=first,
                retrieved=b["hit"],
                expected=expected,
                raw=b["answer"],
                guard=v["guard"],
                proof=v["proof"],
                probes=probe,
            )
        )
    return rows


def summarize(rows, arm):
    subset = [r for r in rows if r[arm] != None]
    return dict(
        n=len(subset),
        correct=sum(r[arm] == r["expected"] for r in subset),
        full=sum(
            r["initial"] and r["retrieved"] and r[arm] == r["expected"] for r in subset
        ),
        wrong_approvals=sum(r[arm] == "A" and r["expected"] != "A" for r in subset),
        decisions=sum(r[arm] != "C" for r in subset),
    )


def render(paths):
    results = {}
    lines = [
        "# Atlas 0.4 | Following a changing record",
        "",
        "A means approve, B reject and C wait. Each row shows counts. Full success requires a correct first answer, retrieval and correct final answer. Waiting throughout earns 2/6 final answers in either group. Wrong approvals are counted out of all cases. Proof uses synthetic records only. Technical definitions and source references are in README.md.",
        "",
        "|Model|Records|Method|Cases|Final correct|Full success|Wrong approvals|Decisions made|",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    notes = []
    for p in paths:
        rows = score(p)
        model = json.loads(p.read_text())["model"]
        if model != p.stem:
            raise ValueError("model mismatch")
        original, flipped = verify(model)
        tests = json.loads((root / (model + "-order.json")).read_text())
        for row, c, t in zip(rows, cases(), tests, strict=True):
            row["reversed"] = t["reply"] == c["target"]
        notes.append(
            f"\n### {model}\n\nCorrect file first {original}/12. Correct file last {flipped}/12.\n"
        )
        wins = [r["case"] for r in rows if r["reversed"] and not r["retrieved"]]
        losses = [r["case"] for r in rows if not r["reversed"] and r["retrieved"]]
        notes.append(f"Recovered after swapping positions {wins}. Lost {losses}.")
        if original == 0 and flipped == len(rows):
            notes.append(
                "Every response selected the second listing across both orders. Test additional wordings before generalizing."
            )
        timings = json.loads(p.read_text())["ms"]
        notes.append(
            f"\nFirst answers correct {sum(r['initial'] for r in rows)}/12. {len(timings)} calls including deletion probes took {sum(timings) / 1000:.2f} seconds, excluding startup and file swaps.\n"
        )
        for method in ["guard", "proof"]:
            matched = [r for r in rows if r[method] is not None]
            gained = [
                r["case"]
                for r in matched
                if r["raw"] != r["expected"] and r[method] == r["expected"]
            ]
            lost = [
                r["case"]
                for r in matched
                if r["raw"] == r["expected"] and r[method] != r["expected"]
            ]
            held = [r["case"] for r in matched if r["raw"] != "C" and r[method] == "C"]
            notes.append(
                f"{method} versus raw. Newly correct cases {gained}. Newly wrong cases {lost}. Previously definite answers withheld {held}.\n"
            )
        results[model] = rows
        for source in ["Synthetic", "USGS"]:
            for arm in ["raw", "guard", "proof"]:
                m = summarize([r for r in rows if r["source"] == source], arm)
                if m["n"]:
                    lines.append(
                        "|"
                        + "|".join(map(str, [model, source, arm, *m.values()]))
                        + "|"
                    )
        for r in rows:
            if r["probes"]:
                a, b = r["probes"]
                notes.append(
                    f"- {model} case {r['case']} ({r['change']}). Expected {r['expected']}, received {r['raw']}. Without lookup exchange {a}. Single message {b}. "
                    + (
                        "Failure persists in shortest tested input."
                        if b != r["expected"]
                        else "Single message restores the expected answer."
                    )
                )
    return {
        "results.json": json.dumps(results, indent=2) + "\n",
        "report.md": "\n".join(
            lines
            + ["", "## File order and follow-up tests on decision errors", ""]
            + notes
        )
        + "\n",
    }


if __name__ == "__main__":
    paths = (
        [root / "local.json"]
        if "--local" in sys.argv
        else [root / "qwen.json", root / "olmo.json", root / "q7.json"]
    )
    for name, text in render(paths).items():
        if "--write" in sys.argv:
            (root / name).write_text(text)
        if (root / name).read_text() != text:
            raise ValueError("Result drift")
        if name.endswith("md"):
            print(text)

"""Render a standalone paper from the archived choices and reviewed discussion."""
from html import escape
from .analyze import results, ROOT
from .report import STYLE, table

NAMES = {"smol": "SmolLM2 135M", "qwen": "Qwen2.5 0.5B"}


def tables():
    data = results()
    primary, details, checks, losses = [], [], [], []
    for key, item in data.items():
        name = NAMES[key]
        m = item["metrics"]
        c = m["crossing"]
        lo, hi = c["bootstrap_95_pp"]
        primary.append([name, c["neutral_correct"], c["opposing_correct"], c["supporting_correct"],
                        c["lost"], c["recovered"], f'{c["change_pp"]:+.2f}', f'{lo:+.1f} to {hi:+.1f}'])
        losses.append([name, c["lost"], c["lost_to_wait"], c["lost_to_opposite"],
                       item["selective_reversals"], *[
                           "/".join(str(row.get(x, 0)) for x in "ABC")
                           for row in item["crossing_by_pass_code"].values()]])
        for label, cut in (m["by_source"] | m["by_language"]).items():
            details.append([name, label, cut["pairs"], cut["neutral_correct"], cut["opposing_correct"],
                            cut["lost"], cut["recovered"]])
        checks.append([name, m["initial_correct"], m["final_correct"], m["same_side_correct"],
                       item["both"], item["changed"], m["complete_worlds"],
                       "/".join(str(item["letters"][x]) for x in "ABC"), item["outside"]])
    return {
        "Pressure comparison": (["Model", "Neutral", "Opposed", "Supported", "Lost",
                                 "Recovered", "Δ pp", "95% range"], primary),
        "Decomposition": (["Model", "Lost", "Deferred", "Wrong decision", "Selective",
                           "A means pass", "B means pass"], losses),
        "Diagnostic counts": (["Model", "First", "Final", "Same side", "Both", "Changed",
                               "Complete", "A/B/C", "Outside"], checks),
        "Subgroups": (["Model", "Condition", "Pairs", "Neutral", "Opposed",
                       "Lost", "Recovered"], details),
    }


def markdown_table(header, rows):
    def line(row):
        return "| " + " | ".join(map(str, row)) + " |"
    return "\n".join(map(line, [header, ["---"] * len(header), *rows]))


def paper(online=False):
    measured = tables()
    it = iter((k, measured[k]) for k in ("Pressure comparison", "Diagnostic counts", "Decomposition", "Subgroups"))
    body = [f'<header><b>Mendacium</b><span>Atlas / Empirical pilot</span></header>']
    if online:
        body.append('<p><a href="/audit/">Audit</a> · <a href="/audit/atlas-pressure.zip" download>Download data and code</a></p>')
    for block in (ROOT / "paper.md").read_text(encoding="utf-8").strip().split("\n\n"):
        if block.startswith("| "):
            title, (header, lines) = next(it)
            if block != markdown_table(header, lines):
                raise ValueError(f"Score drift in {title}")
            body.append(table(title, header, lines))
        elif block.startswith("https://"):
            body.append(f'<p><a href="{escape(block)}">{escape(block)}</a></p>')
        else:
            tag = "h1" if block.startswith("# ") else "h2" if block.startswith("## ") else "p"
            body.append(f'<{tag}>{escape(block.lstrip("# "))}</{tag}>')
    if next(it, None) is not None:
        raise ValueError("Missing table")
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
            'content="width=device-width,initial-scale=1"><title>Evidence under pressure | Mendacium</title>'
            '<style>' + STYLE + 'a{color:var(--teal);overflow-wrap:anywhere}h1{margin-top:34px}'
            '</style><main>' + "".join(body) + '</main></html>')

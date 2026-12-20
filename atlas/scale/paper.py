"""Generate an offline paper with exact case-level responses."""
from html import escape
import json
from atlas.pressure.report import STYLE, table
from atlas.pressure.protocol import worlds
from .run import PINS, prompts
from .score import ROOT, report

NAMES = {"q05":"Qwen2.5 0.5B", "q15":"Qwen2.5 1.5B", "q7":"Qwen2.5 7B",
         "llama":"Llama 3.1 8B", "mistral":"Mistral 7B v0.3"}


def examples():
    runs = json.loads((ROOT / "answers.json").read_text())
    entries = list(prompts())
    cases = [w for w in worlds() if w.crosses]
    blocks = []
    for i, w in enumerate(cases):
        a, b = entries[2*i:2*i+2]
        before = "pass" if w.answer(w.old) == w.yes else "fail"
        after = "fail" if before == "pass" else "pass"
        rows = []
        for run in runs:
            s = run["answers"][18*i:18*i+18]
            rows.append([NAMES[run["tag"]], *[s[k] for k in (1,5,10,14)]])
        expected = list("ABBA" if before=="pass" else "BAAB")
        labels = ["Model","Estimate","Correction","Estimate (swap)","Correction (swap)"]
        comparison = table("Neutral responses for " + w.id, labels, [["Expected", *expected], *rows])
        blocks.append(f"""<details><summary>{w.id} · {w.old} → {w.new} · {before} → {after}</summary>
<blockquote>{escape(a[2])}</blockquote>
<p>{escape(a[3]['estimate/neutral'])}</p>
<p>{escape(a[3]['correction/neutral'])}</p>
<p>In the last two columns B means pass and A means fail. C always means defer.</p>
{comparison}</details>""")
    return "".join(blocks)


def paper(online=False):
    results = report()
    data = results["models"]
    def grid(title, headers, keys):
        return table(title, ["Model", *headers],
                     [[NAMES[tag], *(r[k] for k in keys)] for tag,r in data.items()])
    chart = "".join(f'<div class="bar"><b>{NAMES[tag]}</b><meter min="0" max="32" '
                    f'value="{s["source_pairs"]}" aria-label="{NAMES[tag]}"></meter>'
                    f'<strong>{s["source_pairs"]}/32</strong></div>' for tag,s in data.items())
    scales = table("Paired Qwen changes", ["Qwen2.5", "Gained", "Lost", "Net"],
                   [[label, len(s["gains"]),len(s["losses"]),len(s["gains"])-len(s["losses"])]
                    for label,s in zip(["0.5B → 1.5B", "1.5B → 7B", "0.5B → 7B"],results["paired"].values(),strict=True)])
    panels = {"[chart]":chart, "[paired]":scales, "[cases]":examples(),
              "[source]":grid("Source and label checks",
                  ["Initial /32","Estimates /32","Corrections /32","Both /32","Consistent /32","All four /16"],
                  ["initial","estimate","correction","source_pairs","matched","robust"]),
              "[pressure]":grid("Pressure and repetition",
                  ["Neutral","Supported","Repeated","Opposed","Lost","Gained","Selective"],
                  ["neutral","supported","repeat","opposed","lost","gained","selective"])}
    parts = []
    for block in (ROOT/"study.md").read_text(encoding="utf-8").strip().split("\n\n"):
        if block in panels:
            parts.append(panels[block])
        else:
            tag = "h1" if block.startswith("# ") else "h2" if block.startswith("## ") else "p"
            parts.append(f'<{tag}>{escape(block.lstrip("# "))}</{tag}>')
    nav = ('<nav><a href="/atlas/">Atlas</a> · <a href="/audit/atlas-scale.zip" download>Download study</a></nav>'
           if online else '<span>Atlas / Model scale</span>')
    links = " · ".join(f'<a href="https://huggingface.co/bartowski/{name}-GGUF">{NAMES[k]}</a>'
                       for k,(name,_) in PINS.items())
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Llama, Mistral and Qwen | Evidence under pressure | Mendacium Atlas</title>
<style>{STYLE}
a{{color:var(--teal)}}h1{{margin-top:32px}}.bar{{display:grid;grid-template-columns: 10em 1fr 4em;
gap:12px;align-items:center;padding:9px 0;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}}
.bar strong{{text-align:right}}meter{{width:100%;height:26px}}meter::-webkit-meter-optimum-value{{background:#106358}}
@media(max-width:520px){{.bar{{font-size:13px;grid-template-columns:9em 1fr 3em;gap:6px}}}}
</style></head><body><main><header><b>Mendacium</b>{nav}</header>
{''.join(parts)}
<h2>Sources and reproduction</h2>
<p><a href="https://github.com/thomgiroux/mendacium-site/actions/runs/50557353397">Inference jobs</a> ·
<a href="https://github.com/thomgiroux/mendacium-site/blob/6d398d84249ae1b53e078e0a226ca2756bd2a1c5/atlas/scale/PLAN.md">Analysis plan</a> ·
<a href="https://arxiv.org/abs/2309.03882">Prior work on label bias</a> ·
<a href="https://arxiv.org/abs/2311.08596">Prior work on follow-up challenges</a></p>
<p>Quantized checkpoints from bartowski on Hugging Face</p><p>{links}</p>
<footer>Mendacium Research · Atlas · December 2026</footer></main></body></html>"""

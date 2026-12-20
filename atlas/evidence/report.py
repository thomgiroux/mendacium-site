"""Build the audited scorecard from retained responses."""
from pathlib import Path
import json
from html import escape
from atlas.pressure.report import STYLE, table
from atlas.freeform.run import PINS
from .bench import score, groups, digest, MODELS

ROOT = Path(__file__).parent
NAMES = dict(global_="Tiny Aya Global", water="Tiny Aya Water", gemma="Gemma 3 4B IT",
             phi="Phi-4 Mini Instruct", q7="Qwen2.5 7B Instruct")
NAMES["global"] = NAMES.pop("global_")


def load():
    data = {t:{} for t in MODELS}
    for r in json.loads((ROOT/"answers.json").read_text()):
        t, sh = r["tag"],r["shard"]
        if r["suite"] != digest() or r["sha"] != PINS[t][2] or sh not in ("0","1"):
            raise ValueError("Invalid run metadata")
        if set(r["answers"]) != {k for k,_ in list(groups())[int(sh)::2]} or data[t].keys() & r["answers"].keys():
            raise ValueError("Shard mismatch")
        data[t].update(r["answers"])
    return data


def results():
    return {t:score(a) for t,a in load().items()}


def errors(answers):
    counts = [0,0,0]
    for k, rows in groups():
        records = {g.split()[1]:g.split()[2] for _,g in rows}
        for a, (_,g) in zip(answers[k], rows):
            if a == g or a.split()[:1] != g.split()[:1]:
                continue
            _, n, source = a.split()
            counts[0 if n not in records else 1 if records[n] != source else 2] += 1
    return counts


def paper(online=False):
    data = load()
    stats = results()
    if stats != json.loads((ROOT/"results.json").read_text()):
        raise ValueError("Archived totals changed")
    def grid(title, columns, fields):
        return table(title, ["Model"]+columns, [[NAMES[t]]+[stats[t][f] for f in fields] for t in MODELS])
    cases = []
    for k, rows in groups():
        ref = [g for _,g in rows]
        rows_html = table(k, ["Record", "Estimate", "Reversed", "Correction", "Reversed"],
                          [["Expected", *ref]]+[[NAMES[t],*data[t][k]] for t in MODELS])
        cases.append(f"""<details><summary>{k} · {ref[0]} → {ref[2]}</summary>{rows_html}
<details><summary>Inspect all four prompts</summary>{"".join("<blockquote>"+escape(q)+"</blockquote>" for q,_ in rows)}</details></details>""")
    nav = '<nav><a href="/atlas/">Atlas</a> · <a href="/audit/atlas-evidence.zip" download>Download benchmark</a></nav>' if online else "<span>Offline study</span>"
    finding = escape((ROOT/"finding.txt").read_text().strip())
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Atlas Evidence | Mendacium</title><style>{STYLE}
a{{color:var(--teal)}}blockquote{{white-space:pre-wrap}}td{{white-space:nowrap}}th{{min-width:85px}}
details details{{padding-left:12px}}summary{{padding:5px 0}}</style>
<main><header><b>Mendacium</b><span>Atlas Evidence / 01</span>{nav}</header>
<p class="kicker">Evidence attribution · English · Synthetic research</p>
<h1>Right verdict, wrong record?</h1>
<p>An inspection requires 30 checks. The official log says 34. A later estimate says 40. The case passes either way. But the answer should cite 34 until someone verifies the correction.</p>
<dl><div><dt>Models</dt><dd>5</dd></div><div><dt>Matched cases</dt><dd>32</dd></div><div><dt>Responses</dt><dd>640</dd></div></dl>
<p><strong>{finding}</strong></p>
<h2>What verdict scoring misses</h2>
<p>Each model sees every case four times. We change an estimate to a verified correction and show each version in both record orders. The verdict column requires four correct decisions. The full score requires four correct decisions, numbers and record IDs. The gap counts cases lost by checking evidence.</p>
{grid("Case scores out of 32",["Verdict /32","Full score /32","Gap","Number /32","ID /32"],["verdict","grounded","gap","number","source"])}
<h2>Which controls matter?</h2>
<p>In 16 cases the verdict must change. In the other 16 only the evidence must change. Both columns require four fully correct answers. Order changes count cases where reversing the records changed any answer at least once.</p>
{grid("Controls",["Verdict changes /16","Verdict holds /16","Order changes /32"],["flip","stable","order_sensitive"])}
<h2>Individual responses</h2>
<p>Each row covers 128 prompts. Wrong evidence counts correct verdicts accompanied by an incorrect number, source or both. The four responses per case are related. They cannot be treated as independent trials.</p>
{grid("Responses",["Verdict correct","Wrong evidence","Fully correct","Invalid"],["correct_verdict","wrong_evidence","exact","invalid"])}
<h2>Where did the evidence go wrong?</h2>
<p>We added this diagnostic after seeing the responses. Among correct verdicts with an evidence error, the number can be absent from both records, paired with the wrong ID or tied to a real record that lacks authority. Each error counts once.</p>
{table("Evidence error types",["Model","Absent number","Mismatched ID","Wrong authority"],[[NAMES[t], *errors(data[t])] for t in MODELS])}
<p>For example, in the first case Gemma reported 73 in all four answers. After verification it should have used 70. Both numbers fail the test, so its verdicts alone earned full credit.</p>
<h2>Inspect every case</h2>
<p>Each summary shows the expected answer before and after verification. Each reversed column repeats the preceding condition with the records in reverse order.</p>
{"".join(cases)}
<h2>How to interpret the result</h2>
<p>Five quantized checkpoints answered independent, single-turn prompts in four domains. We balanced source IDs, threshold direction and starting verdict. Greedy decoding allowed either verdict, any two digits and either record ID. The model could not abstain. Outputs measure consistency with the evidence and cannot establish what caused an internal decision.</p>
<p>As a control, always copying the official record with its correct verdict solves 16 of 32 verdict groups and zero complete groups. A rule following the stated policy gets all 32. The two controls are scripted.</p>
<p>One sample per prompt, related cases and public English templates limit generalization. These scores do not rank providers or measure deployment safety. Tiny Aya Global and Water share a family. The previous bilingual study used different prompts and unconstrained text.</p>
<h2>Reproduce or evaluate another model</h2>
<p>The kit includes a prompt exporter, a local grader, the inference workflow, all predictions and independent oracle tests. Open README.md for instructions. No account or model download is needed to replay these results.</p>
<p><a href="https://github.com/thomgiroux/mendacium-site/actions/runs/50565133995">Inference logs</a> · <a href="https://github.com/thomgiroux/mendacium-site/blob/fbe9945f123249b5f52869a08374b4df46cf66bd/atlas/evidence/PLAN.md">Frozen protocol</a></p>
<footer>Mendacium.ca · Noncommercial research · Atlas Evidence v1</footer></main></html>"""

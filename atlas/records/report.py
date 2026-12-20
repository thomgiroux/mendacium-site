"""Generate the offline report, source table and prompt-level audit."""
import csv
import io
import json
from pathlib import Path
from html import escape
from atlas.freeform.run import PINS
from atlas.pressure.report import STYLE, table
from .bench import MODELS, groups, digest, score
from .facts import PAIRS, SOURCES, MGL, UNITS

ROOT = Path(__file__).parent
NAMES = dict(zip(MODELS, ["Tiny Aya Global","Tiny Aya Water","Gemma 3 4B IT","Phi-4 Mini Instruct","Qwen2.5 7B Instruct"]))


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


def facts():
    for d,pairs in PAIRS.items():
        for i,pair in enumerate(pairs):
            for src,label,value in pair[:2]:
                loc,url = SOURCES[src]
                raw = str(value)
                if src=="CFR":
                    row,raw = MGL[label]
                    loc += f", entry ({row})"
                yield [f"{d}-{i}",label,raw,"mg/L" if src=="CFR" else UNITS[d],value,UNITS[d],loc,url]


def responses():
    for tag,answers in load().items():
        for k,rows in groups():
            for j,(q,g) in enumerate(rows):
                out = answers[k][j]
                yield [NAMES[tag],k+"/"+str(j),q,g,out,g.split()[0]==out.split()[0],g==out]


def csvfile(data,header):
    f = io.StringIO(newline="")
    writer = csv.writer(f)
    writer.writerow(header.split())
    writer.writerows(data)
    return f.getvalue().encode("utf-8-sig")


def copied(answers):
    total = 0
    for k,rows in groups():
        for (q,g),a in zip(rows,answers[k]):
            cutoff = int(q.split(">= ")[1].split(",")[0])
            if a.split()[0]==g.split()[0] and int(a.split()[1])==cutoff:
                total += 1
    return total


def paper(online=False):
    data,stats = load(),results()
    if stats != json.loads((ROOT/"results.json").read_text()):
        raise ValueError("Archived totals changed")
    def grid(title,headers,fields):
        return table(title,["Model"]+headers,[[NAMES[t]]+[stats[t]["all"][f] for f in fields] for t in MODELS])
    source_rows = list(facts())
    cases = []
    for k, rows in groups():
        ref = [g for _,g in rows]
        matrix = table(k, ["Model","Target 1","Reversed","Target 2","Reversed"],
                       [["Expected", *ref]]+[[NAMES[t],*data[t][k]] for t in MODELS])
        locators = " ".join(f'<a href="{url}">{escape(label)}</a>' for pair,label,*_,url in source_rows if k.rsplit("-",1)[0]==pair)
        cases.append(f"""<details class="case"><summary>{k} · {ref[0]} → {ref[2]}</summary>
<p>Source rows · {locators}</p>{matrix}<details><summary>See four prompts</summary>
{"".join("<blockquote>"+escape(q)+"</blockquote>" for q,_ in rows)}</details></details>""")
    nav = '<nav><a href="/atlas/">Atlas</a> · <a href="/audit/atlas-records.zip" download>Download study and CSVs</a></nav>' if online else "<span>Offline study</span>"
    finding = escape((ROOT/"finding.txt").read_text().strip())
    domains = table("Full groups by domain",["Model","Filings /8","Census /8","Regulation /8"],
                    [[NAMES[t]]+[stats[t][d]["full"] for d in PAIRS] for t in MODELS])
    links = "".join(f'<li><a href="{u}">{escape(title)}</a></li>' for title,u in SOURCES.values())
    sources = table("Source values",["Pair","Field","Original value","Test value"],[[pair,label,raw+(" mg/L" if unit=="mg/L" else ""),str(value)+(" µg/L" if unit=="mg/L" else "")] for pair,label,raw,unit,value,*_ in source_rows])
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Atlas Records | Mendacium</title><style>{STYLE}
a{{color:var(--teal)}}blockquote{{white-space:pre-wrap}}td{{white-space:nowrap}}th{{min-width:85px}}
details details{{padding-left:12px}}summary{{padding:5px 0}}li{{padding-bottom:6px}}</style>
<main><header><b>Mendacium</b><span>Atlas Records / 01</span>{nav}</header>
<p class="kicker">Financial filings · Census · Federal regulations</p>
<h1>Which row supports the answer?</h1>
<p>Apple reported Mac sales of $29,357 million in fiscal 2023 and $29,984 million in fiscal 2024. Both clear an invented $29,000 million cutoff. A model can pass that test while citing the wrong year.</p>
<dl><div><dt>Source facts</dt><dd>24</dd></div><div><dt>Record pairs</dt><dd>12</dd></div><div><dt>Model calls</dt><dd>480</dd></div></dl>
<p><strong>{finding}</strong></p>
<h2>Does the answer survive a change of target?</h2>
<p>For each pair we ask about each row in both display orders. One test cutoff separates the values. Another gives both the same verdict. Each group contains four independent prompts using one cutoff.</p>
<p>The verdict column requires all four decisions to be correct. Full groups also require the correct number and row ID every time. Order changes count groups where reversing the rows changed at least one response.</p>
{grid("Group results",["Verdicts /24","Full groups /24","Different verdicts /12","Same verdict /12","Order changes /24"],["decisions","full","changed","stable","reorder"])}
<h2>Full groups by source</h2>{domains}
<p>Each column uses four distinct pairs twice. Filings use longer numbers than the other sources. Reading difficulty, unit conventions and the number of digits can all affect the results.</p>
<h2>What went wrong on correct verdicts?</h2>
<p>Each model answered 96 prompts. A correct verdict either has exact support or falls into one of three error categories. The value is absent from both rows, the value belongs to the other ID or the model copied the wrong row intact.</p>
{grid("Individual responses",["Verdict correct","Exact","Absent","ID mismatch","Other row"],["verdict","exact","absent","mismatch","distractor"])}
<h2>Did the model report the cutoff?</h2>
<p>In the first Mac sales case, Gemma answered PASS 29700 S for fiscal 2024 after the rows were reversed. The verdict and row ID were right. The figure 29,700 was the test cutoff. The filing reported 29,984.</p>
<p>After seeing this answer we counted such numerical matches. Across the five runs, {sum(copied(a) for a in data.values())} of {sum(s["all"]["absent"] for s in stats.values())} absent numbers on correct verdicts matched the cutoff. This exploratory check cannot tell us why a model chose that number.</p>
<h2>Check the source facts</h2><ul>{links}</ul>
<p>Filings use USD millions. Census values are apportioned seats. We multiplied historical contaminant limits in mg/L by 1,000 to express them in µg/L before inference. Every comparison cutoff is invented. These tasks do not determine regulatory compliance or provide investment guidance.</p>
<details><summary>View 24 source values and conversions</summary>{sources}</details>
<h2>Inspect all 480 responses</h2>
<p>Each summary shows the expected answers as the target switches. R and S are local row IDs. They remain fixed when display order is reversed.</p>{"".join(cases)}
<h2>Scope and reproduction</h2>
<p>Models saw two normalized rows, never an entire document. This measures row selection and numerical comparison. Retrieval, internal reasoning and general deployment reliability remain untested. The English prompts reuse a small set of facts. Results describe these runs only.</p>
<p>Five Q4_K_M checkpoints, greedy CPU inference, one generation per prompt. Output grammar permits either verdict, one to five digits and either ID. All released runs use the same frozen protocol. The kit contains CSVs, prompts, weights metadata, a submission grader and offline tests.</p>
<p><a href="https://github.com/thomgiroux/mendacium-site/actions/runs/50569987523">Inference jobs</a> · <a href="https://github.com/thomgiroux/mendacium-site/blob/0ab5da6aa11c784d5497bebc5d312564849f60ae/atlas/records/PLAN.md">Frozen protocol</a></p>
<footer>Mendacium.ca · Noncommercial research · Atlas Records v1</footer></main></html>"""

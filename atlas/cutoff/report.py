"""Offline, script-free paper with all paired trials."""
from html import escape
import json
from atlas.pressure.report import STYLE, table
from .analysis import ROOT, NAMES, replay, summary, audit
from .bind import parse
from .design import cases

GIT = "https://github.com/thomgiroux/mendacium-site"
PLAN = GIT+"/blob/f4b92e33cd5ebd16eb92a071967d981d474ca927/atlas/cutoff/PLAN.md"
JOBS = GIT+"/actions/runs/50823088878"
CSS = """
a{color:var(--teal)}h1{max-width:820px}h2{max-width:800px}strong{color:#183d36}
td{white-space:nowrap}tbody tr:last-child{background:#ecf1eb}summary{padding:.25em 0}
blockquote{white-space:pre-wrap;overflow-wrap:anywhere}details details{margin-left:12px}
.chart{margin:1.5rem 0;max-width:800px}.bar{display:grid;gap:14px;align-items:center;
grid-template-columns:135px 1fr 72px;margin:.6rem 0;font-size:14px}
.bar b{text-align:right;font-variant-numeric:tabular-nums}.bar div{background:#e2e6df}
.bar i{height:14px;display:block;background:#176459}.bar:first-child i{background:#95512e}
.note{background:#efeee4;padding:14px 20px;width:100%;max-width:none}
@media(max-width:560px){.bar{grid-template-columns:97px 1fr 56px;font-size:12px;gap:6px}}
"""


def paper(online=False):
    rows = list(replay())
    data = list(summary(rows))
    if data!=json.loads((ROOT/"results.json").read_text()):
        raise ValueError("Summary disagrees with archive")
    stats = {(s["stage"],s["model"],s["arm"]):s for s in data}
    models = [*NAMES.values(),"All"]
    def get(arm,stage="controlled",model="All"):
        return stats[stage,model,arm]
    def metric(field,arm,stage="controlled",model="All"):
        return get(arm,stage,model)[field]
    def by_model(stage):
        header = ["Model","Original"]
        arms = ["baseline"]
        if stage=="controlled":
            header.append("Rule first")
            arms.append("first")
        header += ["Repair","Select ID","Gained","Lost"]
        arms += ["repair","bound"]
        return table("Exact "+stage,header,
                     [[m]+[metric("exact",a,stage,m) for a in arms]+
                      [metric(f,"bound",stage,m) for f in ("gains","losses")] for m in models])
    def tracking():
        return table("Cutoff tracking",["Model","Matches /96","Both /48","Reversed /48",
                                       "Rule first /96","Both first /48"],
            [[m]+[metric(f,a,model=m) for a,fields in [("baseline",["copy","tracks","reversed"]),
                  ("first",["copy","tracks"])] for f in fields] for m in models])
    arms = [("baseline","Original"),("first","Rule first"),("repair","Repair"),("bound","Select ID")]
    def chart():
        return '<div class="chart">'+"".join(
            f'<div class="bar"><span>{label}</span><div><i style="width:{metric("exact",a)/4.8:.3f}%"></i></div>'
            f'<b>{metric("exact",a)/4.8:.1f}%</b></div>' for a,label in arms)+'</div>'
    def outcomes():
        return table("Controlled comparisons",["Method","Verdict","Value","Exact","Cutoff matches","Gained","Lost"],
                     [[label]+[metric(f,a) for f in ("verdict","value","exact","copy","gains","losses")]
                      for a,label in arms])
    def case_details(c):
        batch = [r for r in rows if r["case"]==c.key]
        fields = ["model","cutoff","baseline","first","repair","bound"]
        grid = table(c.key,["Model","Cutoff","Original","Rule first","Repair","Select ID"],
                     [[r[f] for f in fields] for r in batch])
        prompts = "".join("<blockquote>"+escape(q)+"</blockquote>" for _,(q,_) in c.inputs())
        return f"""<details class="case"><summary>{c.key} · {c.target} · expected {batch[0]['expected']}</summary>
        <p>{' &nbsp; / &nbsp; '.join(f'{k} · {label} = {n}' for k,label,n in c.rows)}</p>
        {grid}<details><summary>See all five prompts</summary>{prompts}</details></details>"""
    base,first,bound = get("baseline"),get("first"),get("bound")
    prior,new = get("baseline","records"),get("bound","records")
    strict = list(audit(rows))
    def checks(stage,label):
        part = [r for r in strict if r["stage"]==stage]
        return [label, *[sum(r["status"]==v for r in part) for v in ("verified","corrected","abstain")],
                sum(bool(r["output"]) and r["output"]!=r["expected"] for r in part)]
    check_grid = table("Exploratory audit",["Set","Verified","Corrected","Abstained","Wrong after check"],
                       [checks("controlled","Controlled"),checks("records","Records")])
    paired = [c for c in cases() if len(c.cuts)==2]
    examples = []
    for c in paired:
        for m in models[:-1]:
            a,b = [r for r in rows if r["case"]==c.key and r["model"]==m]
            if all(parse(r["baseline"]) and parse(r["baseline"])[1]==r["cutoff"] for r in (a,b)):
                examples.append((a["bound"]==a["expected"],c,m,a,b))
    example = ""
    if examples:
        _,c,m,a,b = max(examples,key=lambda x:(
            all(parse(r["baseline"])[::2]==parse(r["expected"])[::2] for r in x[3:]),
            x[0], x[2]==NAMES["q7"], -x[3]["cutoff"]))
        example = f"""<h2>One target, two answers</h2>
<p>In {c.key}, the rows read {c.rows[0][1]} = {c.rows[0][2]} and {c.rows[1][1]} = {c.rows[1][2]}.
We asked {m} for {c.target} twice. Only the cutoff changed.
The verdict and ID stayed correct while the reported number changed both times.</p>"""+table("A matched pair",
            ["Cutoff","Expected","Original","Rule first","Select ID"],
            [[r[f] for f in ("cutoff","expected","baseline","first","bound")] for r in (a,b)])
    nav = ('<nav><a href="/audit/records">Atlas Records</a> · <a href="/audit/atlas-cutoff.zip" download>Download study</a></nav>'
           if online else '<span>Offline study</span>')
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Atlas Cutoff | Mendacium</title>
<style>{STYLE}{CSS}</style><main>
<header><b>Mendacium</b><span>Atlas Cutoff / 01</span>{nav}</header>
<p class="kicker">Numerical evidence · Paired experiment</p>
<h1>When the cutoff becomes the answer</h1>
<p>We changed the threshold in a comparison while keeping the correct answer fixed.
In <strong>{base['tracks']} of 240 matched pairs</strong>, the model reported each new threshold as the source value.
The opposite pattern, reporting the unseen alternative both times, occurred in {base['reversed']} pairs.</p>
<dl><div><dt>Checkpoints</dt><dd>5</dd></div><div><dt>New model calls</dt><dd>1,680</dd></div>
<div><dt>Controlled comparisons</dt><dd>480</dd></div></dl>
{example}
<h2>What changed when we moved the rule?</h2>
<p>Each model saw 24 synthetic displays. Both rows served as targets. Two thresholds between the numbers kept the correct verdict,
value and row ID fixed for each target. We also moved the comparison rule ahead of the rows without changing its words.</p>
<p>With the rule last, {base['copy']} of 480 reported values matched the cutoff.
With the rule first, {first['copy']} did. The “both” columns require a match at each threshold.
Reversed counts two matches to the unseen alternative under the original layout.</p>
{tracking()}
<p>Each model has 96 answers and 48 pairs. The totals use 480 answers and 240 pairs. Tiny Aya Global and Water account for 66 of the 74 original pairs that tracked both cutoffs.
A match counts even when the verdict is wrong.</p>
<h2>How often was the entire answer correct?</h2>
<p>We scored the verdict, number and row ID together. The original method generated all three.
Repair replaced a reported cutoff with the cited row’s number, preserving the ID and verdict.
The selector saw only the rows and target. Code retrieved the selected value and compared it to each threshold.</p>
{chart()}{outcomes()}
<p>Gains and losses count individual changes from the original method.
The selector corrected {bound['gains']} failures and introduced {bound['losses']} new errors.
One selection was reused across two thresholds. A wrong selection therefore failed twice.</p>
<p class="note"><strong>Why accuracy matters here.</strong> No source value equals a cutoff in this study.
Looking up a row rules out cutoff matches by construction. The model can still choose the wrong row.
With literal, unique target labels, a direct lookup needs no model and solves every case.</p>
<h2>Exact answers by model</h2>
<p>Each model has 96 comparisons. Gained and lost refer to the selector versus the original.</p>{by_model("controlled")}
<h2>Returning to the original records</h2>
<p>We compared fresh selections with 480 archived responses on 24 facts from Apple and Microsoft filings,
the 2020 US Census and historical federal regulations. In the original run, {prior['copy_correct_verdict']}
correct verdicts cited the cutoff. Repair fixed 35 of these. The other 19 also cited the wrong row.</p>
{by_model("records")}
<p>The selector achieved {new['exact']}/480 exact answers, with {new['losses']} regressions.
This is a separate historical comparison. It uses different prompts and inference runs.
The kit includes all record comparisons, source links, units and conversions.</p>
<h2>When the exact target is known</h2>
<p>In an exploratory check, we passed the original answers through an offline verifier.
It requires a unique label matching the cited ID. It flags a disagreement for review.
For a matching row it recalculates both the value and verdict from the trusted table.</p>
{check_grid}
<p>Each row covers 480 answers. Abstentions count as unanswered. The verifier has enough information to solve the task directly.
It checks consistency with the supplied rows only. The kit includes an example file and the complete verification log.</p>
<h2>Inspect the controlled pairs</h2>
<p>Open any target to see both thresholds, every answer and the five prompts.
Each selection appears twice with its computed verdict and value.</p>
{''.join(case_details(c) for c in paired)}
<h2>What this experiment can establish</h2>
<p>The paired changes measure how outputs respond to threshold text.
They cannot reveal a model’s internal reasoning. The selector changes the output grammar, hides the threshold
and delegates comparison to code. Its effect combines these changes. Exact lookup is appropriate for known target labels.
The optional strict filter rejects a conflicting or ambiguous match and was excluded from the primary scores.</p>
<p>Small correlated English prompts, related models and a single greedy Q4_K_M CPU generation per prompt
limit generalization. No long-document retrieval, source authentication, unit conversion or real-world decision was tested.</p>
<p><a href="{PLAN}">Frozen plan</a> · <a href="{JOBS}">15 model jobs</a> · <a href="{GIT}/actions/runs/50569987523">Historical runs</a></p>
<footer>Mendacium.ca · Noncommercial research · Atlas Cutoff v1</footer></main></html>"""

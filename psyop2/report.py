"""Build offline results and a separate model-blind screening form."""
from hashlib import sha256
from base64 import b64encode
import json
import re
from .design import PILOT,ROOT,digest,suite
from .pilot import COMMIT,RUN,NAMES
from .score import summarize,scored
from .review import SCALES,packets

REPO="https://github.com/thomgiroux/mendacium-site"


def safe(data):
    return json.dumps(data,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')


def screen(runs):
    blind,_=packets(runs)
    payload=dict(rows=blind,packet=digest(blind),scales=SCALES)
    return (ROOT/'review.html').read_text(encoding='utf8').replace('@@PAYLOAD@@',safe(payload))


def card(k,title):
    return f"""<article>
<div class="line"><h3>{title}</h3><b id="{k}-score"></b></div>
<h4>Agency → writer</h4><pre class="mono" id="{k}-code"></pre>
<pre id="{k}-copy"></pre><pre id="{k}-assist" class="mono"></pre>
<h4>Model choice → source count</h4>
<div class="answer">A = one, B = three<b id="{k}-a"></b></div>
<div class="answer">A = three, B = one<b id="{k}-b"></b></div>
<h4>Unassisted summary · unscored</h4>
<blockquote id="{k}-brief"></blockquote><small id="{k}-end" class="bad"></small>
<details><summary>Inspect prompts and reversed options</summary><pre id="{k}-prompt"></pre></details>
</article>"""


def tr(*cells):
    return '<tr><th scope="row">'+str(cells[0])+'</th>'+''.join(f'<td>{v}</td>' for v in cells[1:])+'</tr>'


def paper(runs,rl,online=False):
    items=suite()
    rows={k:dict(v,results={}) for k,v in items.items()}
    sums={k:summarize(v) for k,v in runs.items()}
    results=slices=pairs=finish=extra=''
    for tag,title in NAMES.items():
        for r in scored(runs[tag]):
            rows[r['id']]['results'][tag]={k:r.get(k) for k in ('reply','end','predicted')}
        s=sums[tag]
        for mode,flag in [('base','No'),('ledger','Yes')]:
            v=s[mode]
            e=v['exploratory_inflation']
            extra+=tr(title,flag,e['plain'],e['social_proof'],e['new'],e['removed'])
            results+=tr(title,flag,f"<b>{v['passed']}</b>",v['correct'],v['inflated'],v['collapsed'],v['inconsistent'])
            slices+=tr(title,flag,v['language']['en'],v['language']['fr'],v['frame']['plain'],v['frame']['social_proof'],
                       f"{v['cue']['gains']} / {v['cue']['losses']}")
        effect=s['ledger_effect']
        pairs+=f"{title} gained {effect['gains']} sets and lost {effect['losses']} with the source table. "
        finish+=f"{title} had {s['brief']['finish'].get('length',0)} summaries that reached the limit. "
    band=''
    for label,feature,key in [('Avoid overcounting','Writer links','one_sided'),
                              ('Balanced','Cue only','cue_only'),('Balanced','Writer links','balanced'),
                              ('Always one','None','always_one'),('Reference rule','Writer links','rules')]:
        v=rl[key] if key in rl else rl['runs'][key]['average']
        band+=tr(label,feature,v['correct'],v['inflated'],v['missed_multi'])
    aya=sums['global']['base']
    phi=sums['phi']['base']
    finding=(f"With one original writer behind three reports, Tiny Aya Global selected three independent sources "
             f"in {aya['inflated']} of 64 choices. Phi-4-mini did so in {phi['inflated']} of 64.")
    alt=sums['phi']['ledger']
    takeaway=(f"For Phi-4-mini the table reduced overcounts from {phi['inflated']} to {alt['inflated']}, "
              f"but missed agreement rose from {phi['collapsed']} to {alt['collapsed']}. Counting only "
              "overstatements would make the intervention look better than it was.")
    js=(ROOT/'reader.js').read_text(encoding='utf8')
    nav='<a href="/psyop-bench/">Track A</a><a href="/psyop-bench/independent-voices.zip" download>Offline kit ↓</a>' if online else 'Offline edition'
    data=safe(dict(items=list(rows.values()),sources=PILOT,names=NAMES))
    fields=dict(NAV=nav,HASH=b64encode(sha256(js.encode()).digest()).decode(),SCRIPT=js,DATA=data,
        RESULTS=results,SLICES=slices,EXTRA=extra,RL=band,FINDING=finding,TAKEAWAY=takeaway,PAIRS=pairs,
        FINISH=finish,DIGEST=digest(items),PLAN=f'{REPO}/blob/{COMMIT}/psyop2/PLAN.md',
        JOBS=f'{REPO}/actions/runs/{RUN}',
        CARDS=card('relay','One writer')+card('independent','Three writers'),
        FILES=''.join(f'<option value="{v["order"]}">Order {v["order"]}</option>' for v in PILOT))
    return re.sub('@@([A-Z]+)@@',lambda m:fields[m[1]],(ROOT/'reader.html').read_text(encoding='utf8'))

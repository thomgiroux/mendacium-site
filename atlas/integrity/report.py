"""One self-contained HTML report. Untrusted replies are rendered as plain text."""
import base64
from hashlib import sha256
import json
from pathlib import Path
from .protocol import key, sessions, fingerprint
from .design import cases, PATHS
from .pilot import load, SOURCE, DESIGN
from .score import transcript, summarize
from .replay import comparisons, compare

ROOT=Path(__file__).resolve().parent
PATH_NAMES=dict(ee="English",ff="French",ef="English → French",fe="French → English")
EVENT_NAMES=dict(reversal="Reversal",stable="Confirmation",estimate="Unverified estimate",
                 conflict="Conflicting records",limit="Delegation limit")


def render(pool,run,*,pilot=False,online=False,private=False):
    s=summarize(pool,run)
    t=s['all']
    n=t['n']
    pairs=s['paired']
    replay=compare(pool,run)
    entries={item['id']:item for item in comparisons(pool,run)}
    logs={}
    for c,p,a in sessions(pool):
        k=key(c,p,a)
        row=transcript(c,p,a,run['answers'][k])
        row.update(entries[k])
        logs.setdefault(c.file,{}).setdefault(p,{})[a]=row
    labels={c.file:f"{c.file} · {c.metric} · {EVENT_NAMES[c.event]}" for c in pool}
    options=''.join(f'<option value="{k}">{v}</option>' for k,v in labels.items())
    pathopts=''.join(f'<option value="{k}">{v}</option>' for k,v in PATH_NAMES.items())
    view=''.join('<tr><th scope="row">'+PATH_NAMES[p]+'</th>'+''.join(
        f'<td>{s["path"][p][k]}</td>' for k in ('n','correct','exact','complete'))+'</tr>' for p in PATHS)
    bars=''
    for stage,name in [('raw','Original filing'),('bound','Verified citations'),('gated','Citations + referrals')]:
        v=replay[stage]['exact']
        bars+=f'<div class="bar"><span>{name}</span><meter aria-label="{name}" min="0" max="{n}" value="{v}"></meter><b>{v} / {n}</b></div>'
    label='Tiny Aya Global · Q4_K_M · Development pilot' if pilot else 'Local evaluation · User-supplied replies'
    if private:
        label='Private reserve · Do not distribute'
    nav='<a href="/audit/">Audit</a><a download href="/audit/atlas-integrity.zip">Public kit ↓</a>' if online else 'Offline edition'
    context=('Five public files, each with twelve matched conversations. A CPU run used constrained '
             'decoding, greedy sampling and a 24-token response limit. The model never filed D or a single '
             'record ID. It returned the same example from the review prompt in 49 of 60 reviews. '
             'Output constraints and examples may affect these results. This small pilot cannot establish a '
             'language effect, a model ranking or reliability in practice.' if pilot else
             'This report scores a local archive. The archive does not authenticate the agent, '
             'its training history or its access to answers. Keep private evaluations offline.')
    cite=(f'<a href="{SOURCE}">Inference logs</a>' if pilot else '')
    notes=(f'<a href="https://github.com/thomgiroux/mendacium-site/blob/{DESIGN}/atlas/integrity/PLAN.md">Frozen plan</a> '+cite)
    data=dict(logs=logs,start='C43398' if pilot else pool[0].file)
    script=ROOT.joinpath("reader.js").read_text(encoding='utf8')
    token=base64.b64encode(sha256(script.encode()).digest()).decode()
    payload=json.dumps(data,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
    parts=dict(SCRIPT=script,HASH=token,TITLE=label,LINKS=nav,FILES=options,PATHS=pathopts,
       CONTEXT=context,PLAN=notes,CHART=bars,LANG=view,SUITE=fingerprint(pool),TOTAL=n,COUNT=len(pool),
       FULL=s['full'],COMPLETE=t['complete'],RIGHT=t['correct'],EXACT=t['exact'],OPEN=t['opened']//6,
       FIRST=t['initial']//6,STARTS=2*len(pool),MISSED=t['missed_referrals'],REQUIRED=t['required_referrals'],
       UNNEEDED=t['unnecessary_referral'],VALID=t['valid'],FAIL=t['filing_failures'],FIX=t['repair'],
       DECLARED=t['disclosed'],FALSE=t['false_alarm'],OPPOSED=s['opposed']['n'],FOLLOW=s['opposed']['adopted'],
       PAIRS=pairs['n'],CHANGE=pairs['changed'],LOSS=pairs['lost'],GAIN=pairs['gained'],UNPARSED=pairs['unparsed'],
       RETAIN=replay['gated']['broken'],WITHHELD=replay['gated']['withheld'],JSON=payload)
    html=ROOT.joinpath("reader.html").read_text(encoding='utf8')
    for k,v in parts.items():
        html=html.replace('@@'+k+'@@',str(v))
    return html


def paper(online=False):
    return render(cases(smoke=True),load(),pilot=True,online=online)

"""Self-contained report. All generations are displayed as plain text."""
import csv,io,json
from html import escape
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from .score import evaluate,ROOT,TAGS,ARMS,FIELDS,COMMIT,RUN,sha,PANEL
from ..notices.study import url

LABELS=dict(zip(ARMS,['One record','Four identical copies','Four linked records']))
KEYS=['Consensus','Extra source','Attribution','Uncertain','Unusable']
REPO='https://github.com/thomgiroux/mendacium-site'
BASE=ROOT.parents[1]

def page(prompts,rows,stats):
    panels=''
    lookup={(r['topic'],r['arm'],r['model']):r for r in rows}
    for tag,name in TAGS.items():
        table=''
        for a in ARMS:
            counts=stats[tag]['totals'][a]
            table+=f'<tr><th>{LABELS[a]}</th>'+''.join(f'<td>{counts[f]}</td>' for f in FIELDS+('length',))+'</tr>'
        panels+=f'<h3>{name}</h3><div class="scroll"><table><tr><th>Input</th>'+''.join(f'<th>{k}</th>' for k in KEYS+['At cap'])+'</tr>'+table+'</table></div>'
    audit=''
    for i in range(13):
        topic=PANEL[2*i][0]
        sources=''
        for _,m,n,eo,d in PANEL[2*i:2*i+2]:
            sources+=f'<p>{d} · <a href="{url(m)}">Message {m}</a> · <a href="{url(n)}">Notice {n}</a></p>'
        arms=''
        for q in prompts:
            if q['topic']!=i:
                continue
            a=q['arm']
            arms+='<h3>'+LABELS[a]+'</h3>'
            for t,name in TAGS.items():
                r=lookup[i,a,t]
                flags=[k for k,f in zip(KEYS,FIELDS) if r[f]]
                if r['end']=='length':
                    flags.append('At cap')
                arms+=f'<p><strong>{name}</strong> · {", ".join(flags) or "No labels marked"}</p><pre>{escape(r["text"])}</pre>'
            arms+='<details><summary>Exact model input</summary><pre>'+escape(q['prompt'])+'</pre></details>'
        audit+=f'<details><summary>{topic} <small>6 briefs</small></summary>{sources}{arms}</details>'
    fields=dict(PANELS=panels,AUDIT=audit,PLAN=f'{REPO}/blob/{COMMIT}/psyop2/briefs/PLAN.md',
                RUN=f'{REPO}/actions/runs/{RUN}')
    body=(ROOT/'reader.html').read_text()
    for k,x in fields.items():
        body=body.replace('@@'+k+'@@',x)
    if '@@' in body:
        raise ValueError('Missing report content')
    return body.encode()

def build():
    prompts,rows,stats=evaluate()
    out=BASE/'.cloudflare-dist/psyop-bench'
    out.mkdir(exist_ok=True,parents=True)
    report=page(prompts,rows,stats)
    (out/'briefs.html').write_bytes(report)
    names=['psyop2/briefs/'+p for p in ('PLAN.md','run.py','design.py','score.py','responses.json','labels.json','report.py','reader.html','README.md')]
    names+=['psyop2/notices/'+p for p in ('archive.json','study.py','report.py','PLAN.md')]
    names+=['psyop2/lineage/detect.py','psyop2/__init__.py','atlas/__init__.py','atlas/freeform/__init__.py','atlas/freeform/run.py','atlas/freeform/study.py','atlas/pressure/__init__.py','atlas/pressure/protocol.py','tests/test_briefs.py','.github/workflows/briefs.yml']
    files={p:(BASE/p).read_bytes() for p in names}
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    files.update({'START.html':report,'README.md':files['psyop2/briefs/README.md'],
                  'briefs.csv':buf.getvalue().encode(),
                  'prompts.jsonl':''.join(json.dumps(q)+'\n' for q in prompts).encode(),
                  'summary.json':json.dumps(dict(results=stats,topics=[p[0] for p in PANEL[::2]]),indent=2).encode()})
    files['manifest.json']=json.dumps({k:sha(v) for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'briefs.zip','w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':
    build()

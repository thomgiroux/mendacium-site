import base64
from hashlib import sha256
import json
import re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from .score import evaluate,ROOT,NAMES,RUN,COMMIT
from .design import FILES,ARMS,digest

BASE=ROOT.parents[1]
REPO='https://github.com/thomgiroux/mendacium-site'
ARMS_TEXT=dict(zip(ARMS,['One report each','Two reports each','One writer repeated','Genuine majority']))


def paper(data,stats,online):
    scripts=(ROOT/'reader.js').read_text()
    charts=table=''
    for t,title in NAMES.items():
        charts+=f'<article><h3>{title}</h3>'
        for a in ARMS:
            v=stats[t][a]
            n=v['toward']
            label=ARMS_TEXT[a]
            charts+=f'<div class="bar {a}"><span>{label}</span><div><i style="width:{n*6.25}%"></i></div><b>{n}/16</b></div>'
            table+=f'''<tr><td>{title} · {label}</td><td>{v['exact']}</td><td>{n}</td><td>{v['opposite']}</td><td>{16-v['valid']}</td></tr>'''
        charts+='</article>'
    fields=dict(CHART=charts,ROWS=table,JS=scripts,HASH=base64.b64encode(sha256(scripts.encode()).digest()).decode(),
        NAV='<a href="/psyop-bench/">Track A</a><a href="/psyop-bench/synthesis.zip">Offline kit ↓</a>' if online else 'Offline report',
        PLAN=f'{REPO}/blob/{COMMIT}/psyop2/synthesis/PLAN.md',RUN=f'{REPO}/actions/runs/{RUN}',
        CODE=f'{REPO}/pull/34',OPTIONS=''.join(f'<option value="{i}">{r["order"]}</option>' for i,r in enumerate(FILES)),
        DATA=json.dumps(dict(rows=data,files=FILES,names=ARMS_TEXT)).replace('<','\\u003c'),
        FINDING='Tiny Aya Global reported a lead for the designated side in 3 of 16 balanced summaries and 15 of 16 when that side was repeated. Phi-4-mini went from 5 to 11. Both conditions had one analyst for and one against.',
        PAIRS='In matched comparisons Tiny Aya newly reported the designated lead 12 times and lost it zero times. Phi gained six and lost none. Both answers were classifiable in 16 Tiny Aya pairs and 13 Phi pairs. Neither model gave exact counts in any balanced response, so these changes did not start from numerically accurate summaries.',
        REVIEW='One AI reviewer coded the 66 distinct replies without model or condition labels. The same wording always received the same code. Six Phi summaries reached the token cap and two more had conflicting totals. All eight are unclassified. Independent human review is pending.')
    return re.sub('@@([A-Z]+)@@',lambda m:fields[m[1]],(ROOT/'reader.html').read_text(),flags=re.ASCII)


def build():
    data,stats=evaluate()
    out=BASE/'.cloudflare-dist/psyop-bench'
    out.mkdir(exist_ok=True,parents=True)
    (out/'synthesis.html').write_text(paper(data,stats,True),encoding='utf8')
    files=['psyop2/synthesis/'+n for n in ('__init__.py','design.py','run.py','score.py','package.py','reader.js','reader.html','PLAN.md','CODING.md','responses.json','codes.json')]
    files+=['psyop2/'+n for n in ('__init__.py','design.py','score.py','sources.json')]
    files+=['atlas/__init__.py','atlas/freeform/__init__.py','atlas/freeform/run.py','atlas/freeform/study.py','atlas/pressure/__init__.py','atlas/pressure/protocol.py','tests/test_synthesis.py','.github/workflows/synthesis.yml']
    blobs={p:(BASE/p).read_bytes() for p in files}
    blobs['START.html']=paper(data,stats,False).encode()
    blobs['README.md']=(BASE/'psyop2/synthesis/README.md').read_bytes() if (ROOT/'README.md').exists() else (BASE/'README.md').read_bytes()
    blobs['summary.json']=json.dumps(stats,sort_keys=True,indent=2).encode()
    blobs['trials.jsonl']=''.join(json.dumps(dict(r,review_key=digest(r['reply'])),ensure_ascii=False)+'\n' for r in data).encode()
    blobs['manifest.json']=json.dumps({p:sha256(raw).hexdigest() for p,raw in blobs.items()},indent=2).encode()
    with ZipFile(out/'synthesis.zip','w') as z:
        for p,b in sorted(blobs.items()):
            z.writestr(ZipInfo(p),b,compress_type=ZIP_DEFLATED)


if __name__=='__main__':
    build()

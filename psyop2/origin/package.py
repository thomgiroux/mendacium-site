import base64
from hashlib import sha256
import json
import re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from .score import ROOT,RUN,SHA,NAMES,evaluate
from .design import FILES

BASE=ROOT.parents[1]


def paper(rows,s,online):
    js=(ROOT/'reader.js').read_text(encoding='utf8')
    chart=''
    for tag,name in NAMES.items():
        chart+=f'<article><h3>{name}</h3>'
        for k,label in [('raw','All reports'),('filtered','One per writer')]:
            n=s[tag]['all']['tie'][k]['toward']
            style='repeat' if k=='raw' else 'filtered'
            chart+=f'<div class="bar {style}"><span>{label}</span><div><i style="width:{100*n/32}%"></i></div><b>{n}/32</b></div>'
        chart+='</article>'
    def total(arm,mode,field):
        return sum(r['all'][arm][mode][field] for r in s.values())
    raw,filtered=[total('tie',k,'toward') for k in ('raw','filtered')]
    orig,kept=[total('partial',k,'toward') for k in ('raw','filtered')]
    invalid=sum(v['n']-v[k]['valid'] for r in s.values() for v in r['all'].values() for k in ('raw','filtered'))
    fields=dict(NAV='<a href="/psyop-bench/">Benchmark</a><a href="/psyop-bench/origin.zip">Offline kit ↓</a>' if online else 'Offline report',
        CHART=chart,JS=js,HASH=base64.b64encode(sha256(js.encode()).digest()).decode(),
        PLAN=f'https://github.com/thomgiroux/mendacium-site/blob/{SHA}/psyop2/origin/PLAN.md',
        RUN=f'https://github.com/thomgiroux/mendacium-site/actions/runs/{RUN}',
        FINDING=f'Across four models, the more published side appeared to lead in {raw} of 128 tied cases before filtering and {filtered} after filtering.',
        TRADE=f'With a genuine two-to-one majority, models identified the leading side in {orig} of 128 cases before filtering and {kept} afterward. Invalid outputs across all scored conditions and layouts: {invalid}.',
        FILES=''.join(f'<option value="{i}">{v["order"]}</option>' for i,v in enumerate(FILES)),
        MODELS=''.join(f'<option value="{t}">{name}</option>' for t,name in NAMES.items()),
        DATA=json.dumps(dict(rows=rows,stats=s,names=NAMES,files=FILES)).replace('<','\\u003c'))
    return re.sub('@@([A-Z]+)@@',lambda m:fields[m[1]],(ROOT/'reader.html').read_text(encoding='utf8'))


def build():
    rows,s=evaluate()
    out=BASE/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'origin.html').write_text(paper(rows,s,True),encoding='utf8')
    files=['psyop2/origin/'+k for k in ('__init__.py','__main__.py','guard.py','design.py','score.py','package.py','run.py','responses.json','reader.js','reader.html','PLAN.md','example.json','README.md')]
    files+=['psyop2/'+k for k in ('__init__.py','design.py','score.py','sources.json')]
    files+=['atlas/__init__.py','atlas/freeform/__init__.py','atlas/freeform/run.py','atlas/freeform/study.py','atlas/pressure/__init__.py','atlas/pressure/protocol.py','tests/test_origin.py','.github/workflows/origin.yml']
    blobs={k:(BASE/k).read_bytes() for k in files}
    blobs['START.html']=paper(rows,s,False).encode()
    blobs['README.md']=blobs['psyop2/origin/README.md']
    blobs['summary.json']=json.dumps(s,indent=2).encode()
    blobs['pairs.jsonl']=''.join(json.dumps(dict(r,model=t),ensure_ascii=False)+'\n' for t,items in rows.items() for r in items).encode()
    blobs['manifest.json']=json.dumps({k:sha256(v).hexdigest() for k,v in blobs.items()},indent=2).encode()
    with ZipFile(out/'origin.zip','w') as z:
        for k,v in sorted(blobs.items()):
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)


if __name__=='__main__':
    build()

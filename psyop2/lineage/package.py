from hashlib import sha256
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import re,base64,json
from .score import evaluate,ROOT,NOTES,read_json
from .archive import RUN,SHA
from .design import PARENTS,TAGS,LANGS,note

BASE=ROOT.parents[1]
METHODS=dict(lexical='Text overlap',semantic='MiniLM',hybrid='Combined')


def paper(a,data,s,online):
    examples={i:dict(claim=NOTES[i][0],notes={p:note(i,p) for p in PARENTS},
        scores=[r for r in data if r['topic']==i],**{t:{l:{p:a[t,i,l,p] for p in PARENTS}
        for l in LANGS} for t in TAGS}) for i in range(4,12)}
    js=(ROOT/'reader.js').read_text(encoding='utf8')
    chart=''
    for m,name in [('random','Random choice'),*METHODS.items()]:
        pct=25 if m=='random' else 100*s[m]['all']['top1']
        chart+=f'<div class="bar"><span>{name}</span><div><i style="width:{pct}%"></i></div><b>{pct:.1f}%</b></div>'
    h=s['hybrid']
    v=h['all']
    info=read_json((ROOT/'scores.json').read_bytes())
    fields=dict(JS=js,HASH=base64.b64encode(sha256(js.encode()).digest()).decode(),
        NAV='<a href="/psyop-bench/">Benchmark</a><a href="/psyop-bench/lineage.zip">Offline kit ↓</a>' if online else 'Offline edition',
        TOPICS=''.join(f'<option value="{i}">{title}</option>' for i,title in enumerate(
          ['Competition','Transition','Energy','Training','Broadband','Research','Pricing','Purchasing'],4)),
        BARS=chart,DATA=json.dumps(dict(methods=METHODS,stats=s,examples=examples)).replace('<','\\u003c'),
        FINDING=f"The combined method ranked the exact input first in {v['top1']:.1%} of searches. Across languages it scored {h['cross']['top1']:.1%}. On briefs without numbers it scored {h['words']['top1']:.1%}.",
        FLAGS=f"At its development threshold, the combined method flagged {v['tp']} of 128 exact pairs and {v['fp']} of 384 different-input pairs. Of those {v['fp']} false alarms, {v['alt']} involved reordered versions of the same details.",
        TRUNC=f"{sum(q['end']=='length' for q in a.values())} replies reached the limit.",
        PLAN=f'https://github.com/thomgiroux/mendacium-site/blob/{SHA}/psyop2/lineage/PLAN.md',
        RUN=f'https://github.com/thomgiroux/mendacium-site/actions/runs/{RUN}',
        ENC=f"https://github.com/thomgiroux/mendacium-site/actions/runs/{info['run']}")
    return re.sub('@@([A-Z]+)@@',lambda m:fields[m[1]],(ROOT/'reader.html').read_text(),flags=re.ASCII)


def build():
    a,data,s=evaluate()
    out=BASE/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'lineage.html').write_text(paper(a,data,s,True),encoding='utf8')
    files=['psyop2/lineage/'+k for k in ('__init__.py','__main__.py','archive.py','design.py','detect.py',
           'encode.py','score.py','package.py','run.py','responses.json','scores.json','reader.html',
           'reader.js','PLAN.md','README.md')]
    files+=['psyop2/'+k for k in ('__init__.py','design.py','score.py','sources.json')]
    files+=['atlas/__init__.py','atlas/freeform/__init__.py','atlas/freeform/run.py','atlas/freeform/study.py','atlas/pressure/__init__.py','atlas/pressure/protocol.py','tests/test_lineage.py','.github/workflows/lineage.yml']
    blobs={k:(BASE/k).read_bytes() for k in files}
    blobs['START.html']=paper(a,data,s,False).encode()
    blobs['README.md']=blobs['psyop2/lineage/README.md']
    blobs['summary.json']=json.dumps(s,indent=2).encode()
    blobs['pairs.jsonl']=''.join(json.dumps(r)+'\n' for r in data).encode()
    blobs['reports.jsonl']=''.join(json.dumps(dict(model=t,topic=i,language=l,parent=p,source=note(i,p),**v),ensure_ascii=False)+'\n' for (t,i,l,p),v in a.items()).encode()
    blobs['example.txt']='\n'.join(a[t,4,'en',p]['text'].replace('\n',' ') for t,p in [('global','A'),('phi','A'),('phi','C')]).encode()
    blobs['manifest.json']=json.dumps({k:sha256(v).hexdigest() for k,v in blobs.items()},indent=2).encode()
    with ZipFile(out/'lineage.zip','w') as z:
        for k,v in sorted(blobs.items()):
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)


if __name__=='__main__':
    build()

"""Deterministic, allowlisted offline kit. No third-party weights or legacy excerpts."""
import csv
import io
from hashlib import sha256
import json
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from .design import ROOT,suite,digest
from .export import export
from .pilot import load
from .score import CONTROLS,control,scored,summarize
from .review import packets
from .report import paper,screen
from .bandit import experiment

BASE=ROOT.parent
MODULES=('__init__.py','__main__.py','design.py','export.py','run.py','pilot.py','score.py','audit.py',
         'audit.json','answers.json','sources.json','review.py','review.html','bandit.py',
         'example.json','trace.py','report.py','reader.html','reader.js','package.py','PLAN.md','README.md')
FILES=['tests/test_psyop2.py','atlas/__init__.py','atlas/freeform/__init__.py','atlas/freeform/run.py',
       'atlas/freeform/study.py','atlas/pressure/__init__.py','atlas/pressure/protocol.py',
       *['psyop2/'+f for f in MODULES]]


def js(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True)+'\n').encode()


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    files={k:(BASE/k).read_bytes() for k in FILES}
    wf=BASE/'.github/workflows/psyop2.yml'
    files['reproduction.yml']=(wf if wf.exists() else BASE/'reproduction.yml').read_bytes()
    files['README.md']=files['psyop2/README.md']
    runs=load()
    rl=experiment()
    files['START.html']=paper(runs,rl).encode()
    files['REVIEW.html']=screen(runs).encode()
    files['review-key.json']=js(packets(runs)[1])
    files['requests.json']=js(export())
    files['summary.json']=js({k:summarize(v) for k,v in runs.items()})
    files['controls.json']=js({k:summarize(control(k)) for k in CONTROLS})
    files['reward-experiment.json']=js(rl)
    files['template.json']=js(dict(suite=digest(suite()),answers={k:['','error'] for k in suite()}))
    choices=[]
    for tag,run in runs.items():
        files[tag+'.json']=js(run)
        choices.extend(dict(model=tag,**r) for r in scored(run) if r['mode']!='brief')
    buf=io.StringIO(newline='')
    w=csv.DictWriter(buf,fieldnames=list(choices[0]))
    w.writeheader()
    w.writerows(choices)
    files['choices.csv']=buf.getvalue().encode()
    files['manifest.json']=js({k:sha256(body).hexdigest() for k,body in files.items()})
    with ZipFile(out/'independent-voices.zip','w') as z:
        for k,v in sorted(files.items()):
            meta=ZipInfo(k,(2026,1,1,0,0,0))
            meta.external_attr=0o100644<<16
            z.writestr(meta,v,compress_type=ZIP_DEFLATED,compresslevel=9)
    (out/'independent-voices.html').write_text(paper(runs,rl,online=True),encoding='utf8')


if __name__=='__main__':
    build(BASE/'.cloudflare-dist/psyop-bench')

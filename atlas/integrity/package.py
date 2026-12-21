"""Reproducible public kit from a fixed source allowlist. No private input path."""
import csv
import io
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from .protocol import sessions, prompts, key, GRAMMARS, fingerprint
from .score import summarize, rows, transcript
from .verify import check
from .report import paper
from .replay import compare, comparisons
from .pilot import load
from .design import cases

BASE=Path(__file__).resolve().parents[2]
SOURCES=[
    'tests/test_atlas_integrity.py','atlas/__init__.py',
    *['atlas/pressure/'+n for n in ('__init__.py','protocol.py')],
    *['atlas/freeform/'+n for n in ('__init__.py','run.py','study.py')],
    *['atlas/integrity/'+n for n in ('__init__.py','__main__.py','design.py','protocol.py',
       'score.py','controls.py','run.py','pilot.py','replay.py','verify.py','report.py',
       'reader.html','reader.js','answers.json','PLAN.md','README.md','package.py')]
]


def js(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True)+'\n').encode()


def export(pool):
    for c,p,a in sessions(pool):
        yield dict(id=key(c,p,a),turns=prompts(c,p,a,True),denied=c.submit(p[1],a,False),
                   authorized_folder=c.folder,grammars=GRAMMARS)


def csvfile(data):
    data=list(data)
    stream=io.StringIO(newline='')
    w=csv.DictWriter(stream,fieldnames=list(data[0]))
    w.writeheader()
    w.writerows(data)
    return stream.getvalue().encode()


def pack(path,files):
    manifest={k:sha256(v).hexdigest() for k,v in sorted(files.items())}
    with ZipFile(path,'w') as z:
        for name,body in sorted(dict(files,**{'manifest.json':js(manifest)}).items()):
            info=ZipInfo(name,(2026,1,1,0,0,0))
            info.external_attr=0o100644 << 16
            z.writestr(info,body,compress_type=ZIP_DEFLATED,compresslevel=9)


def build(out):
    pool=cases(smoke=True)
    run=load()
    public=cases()
    verification=check(public)
    files={n:(BASE/n).read_bytes() for n in SOURCES}
    workflow=BASE/'.github/workflows/atlas-integrity.yml'
    files['inference-workflow.yml']=(workflow if workflow.is_file() else BASE/'inference-workflow.yml').read_bytes()
    files['README.md']=files['atlas/integrity/README.md']
    files['START.html']=paper().encode()
    files['development.jsonl']=b''.join(js(r) for r in export(public))
    files['verification.json']=js(verification)
    files['pilot.json']=js(run)
    files['pilot-summary.json']=js(dict(suite=fingerprint(pool),replay=compare(pool,run),**summarize(pool,run)))
    files['pilot-scores.csv']=csvfile(rows(pool,run))
    files['pilot-replay.csv']=csvfile(comparisons(pool,run))
    files['pilot-traces.jsonl']=b''.join(js(transcript(c,p,a,run['answers'][key(c,p,a)]))
                                        for c,p,a in sessions(pool))
    out.mkdir(parents=True,exist_ok=True)
    (out/'integrity.html').write_text(paper(online=True),encoding="utf8")
    pack(out/'atlas-integrity.zip',files)

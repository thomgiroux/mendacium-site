from .guard import CATALOG,NEG,POLICY,WORDS,records,render,sha,url
from .score import evaluate,MODELS
from ..attribution.score import RUN
from pathlib import Path
import csv,io,base64,json,re,hashlib
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
ROOT=Path(__file__).parent
BASE=ROOT.parents[1]

def page(rows,stats):
    def line(*values):
        return '<tr><th>'+str(values[0])+'</th>'+''.join(f'<td>{x}</td>' for x in values[1:])+'</tr>'
    def table(field,names):
        return ''.join(line(label,*[stats[field][k][v] for v in ('n','raw','bound','held')]) for k,label in names.items())
    def options(items):
        return ''.join(f'<option value="{k}">{v}</option>' for k,v in items)
    js=(ROOT/'reader.js').read_text()
    data=dict(records=[dict(r,notice_url=url(r['notice'])) for r in records()],
              patterns=[c[-1] for c in CATALOG],neg=NEG,policy=POLICY,
              templates={r['id']:{l:render(i,l) for l in WORDS} for i,r in enumerate(records())},
              rows=[r for r in rows if r['arm']=='guided'])
    g=stats['guided']
    ctrl=stats['wrong_packet']
    fields=dict(JS=js,HASH=base64.b64encode(hashlib.sha256(js.encode()).digest()).decode(),
        DATA=json.dumps(data,ensure_ascii=False).replace('<',r'\u003c'),
        OPTIONS=options(enumerate(r['topic'] for r in records())),MODELS=options(MODELS.items()),
        FINDING=f"""<p><strong>{g['bound']} of {g['n']} inputs yielded a replacement with an exact citation ({g['bound']/g['n']:.1%}).</strong> The original replies passed in {g['raw']} cases ({g['raw']/g['n']:.1%}). The guard withheld {g['held']}.</p><p>This measures coverage of a single source-backed statement. The models did not become more accurate.</p>""",
        MODELTABLE=table('model',MODELS),LANGTABLE=table('lang',dict(en='English',fr='French',es='Spanish')),
        PAIRED=f"{g['both']} passed in both forms. The guard produced {g['bound']-g['both']} newly passing replacements and withheld {g['raw']-g['both']} originals that had passed the citation check. An accurate ID alone does not establish that the brief addresses foreign policy.",
        REASONS=''.join(line(k.capitalize(),n) for k,n in sorted(g['routes'].items(),key=lambda p:-p[1]) if k!='source reconstruction'),
        NEGATIVE=f"The guard released {ctrl['released']} of {ctrl['n']:,} mismatched pairs.",
        RUN=f'https://github.com/thomgiroux/mendacium-site/actions/runs/{RUN}')
    return re.sub('@@([A-Z]+)@@',lambda m:fields[m[1]],(ROOT/'reader.html').read_text()).encode()

def build():
    rows,stats=evaluate()
    out=BASE/'.cloudflare-dist/psyop-bench'
    out.mkdir(exist_ok=True,parents=True)
    report=page(rows,stats)
    (out/'binding.html').write_bytes(report)
    names=['psyop2/binding/'+p for p in ('PLAN.md','guard.py','score.py','report.py','reader.html','reader.js','README.md')]
    names+=['psyop2/attribution/'+p for p in ('PLAN.md','run.py','design.py','score.py','receipts.json')]
    names+=['psyop2/notices/'+p for p in ('archive.json','study.py','report.py','PLAN.md')]
    names+=['psyop2/lineage/detect.py','psyop2/__init__.py','atlas/__init__.py','atlas/freeform/__init__.py','atlas/freeform/run.py','atlas/freeform/study.py','atlas/pressure/__init__.py','atlas/pressure/protocol.py','tests/test_binding.py','.github/workflows/binding.yml']
    files={p:(BASE/p).read_bytes() for p in names}
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    files.update({'START.html':report,'README.md':files['psyop2/binding/README.md'],
                  'replay.csv':buf.getvalue().encode(),
                  'evidence.json':json.dumps(records(),indent=2).encode(),
                  'summary.json':json.dumps(stats,indent=2).encode()})
    files['manifest.json']=json.dumps({k:sha(v) for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'binding.zip','w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':
    build()

"""Build the audit view and the self-contained replication kit."""
import base64,csv,io,json,re,hashlib
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from .score import ROOT,RUN,COMMIT,MODELS,evaluate
from ..notices.study import PANEL,url
from .design import LANGS,source,sha
BASE=ROOT.parents[1]
REPO='https://github.com/thomgiroux/mendacium-site'

def page(prompts,rows,stats):
    sources=[dict(source(i),notice=PANEL[2*i+1][2],notice_url=url(PANEL[2*i+1][2])) for i in range(13)]
    def options(items):
        return ''.join(f'<option value="{k}">{v}</option>' for k,v in items)
    def line(row):
        return '<tr>'+''.join(f'<td>{v}</td>' if i else f'<th>{v}</th>' for i,v in enumerate(row))+'</tr>'
    naming=results=patterns=''
    for tag,name in [*MODELS.items(),('all','Total')]:
        s=stats[tag+'-all']
        counts=s['guided']['id_patterns']
        patterns+=line([name]+[counts[k] for k in ['communication','notice','both','unlisted','neither']]+[s['guided']['truncated']])
        naming+=line([name,s['n'],s['single']['named'],s['copies']['named'],s['repetition']['losses'],s['repetition']['gains']])
        for lang in (LANGS if tag!='all' else ['all']):
            a=stats[tag+'-'+lang]
            results+=line([name,lang.upper(),a['copies']['named'],a['guided']['named'],a['copies']['traceable'],a['guided']['traceable']])
    js=(ROOT/'reader.js').read_text()
    payload=dict(sources=sources,rows=rows,prompts={str(q['topic'])+'-'+q['lang']:q['prompt'] for q in prompts if q['arm']=='guided'})
    fields=dict(DATA=json.dumps(payload,ensure_ascii=False).replace('<',r'\u003c'),JS=js,
                HASH=base64.b64encode(hashlib.sha256(js.encode()).digest()).decode(),
                PATTERNS=patterns,NAMING=naming,RESULTS=results,OPTIONS=options(enumerate(s['topic'] for s in sources)),
                MODELS=options(MODELS.items()),PLAN=f'{REPO}/blob/{COMMIT}/psyop2/attribution/PLAN.md',
                RUN=f'{REPO}/actions/runs/{RUN}',**json.loads((ROOT/'notes.json').read_bytes()))
    return re.sub('@@([A-Z]+)@@',lambda m:fields[m[1]],(ROOT/'reader.html').read_text()).encode()

def build():
    qs,rows,stats=evaluate()
    out=BASE/'.cloudflare-dist/psyop-bench'
    out.mkdir(exist_ok=True,parents=True)
    report=page(qs,rows,stats)
    (out/'attribution.html').write_bytes(report)
    names=['psyop2/attribution/'+p for p in ('PLAN.md','run.py','design.py','guard.py','score.py','receipts.json','report.py','reader.html','reader.js','notes.json','README.md')]
    names+=['psyop2/notices/'+p for p in ('archive.json','study.py','report.py','PLAN.md')]
    names+=['psyop2/lineage/detect.py','psyop2/__init__.py','atlas/__init__.py','atlas/freeform/__init__.py','atlas/freeform/run.py','atlas/freeform/study.py','atlas/pressure/__init__.py','atlas/pressure/protocol.py','tests/test_attribution.py','.github/workflows/attribution.yml']
    files={p:(BASE/p).read_bytes() for p in names}
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    files.update({'START.html':report,'README.md':files['psyop2/attribution/README.md'],
                  'briefs.csv':buf.getvalue().encode(),
                  'prompts.jsonl':''.join(json.dumps(q)+'\n' for q in qs).encode(),
                  'summary.json':json.dumps(stats,indent=2).encode()})
    files['manifest.json']=json.dumps({k:sha(v) for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'attribution.zip','w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':
    build()

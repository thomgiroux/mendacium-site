from .score import read,evaluate,summarize
from .engine import ROOT,sha
import re,json,base64,hashlib,io,csv
from html import escape
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
BASE=ROOT.parents[1]
REPO='https://github.com/thomgiroux/mendacium-site'
NAMES=dict(generated='Tiny Aya generation',support1='Paraphrase 1',support2='Paraphrase 2',reversal='Reversal',mutation='Changed detail',addition='Extra assertion',unrelated='Different record')

def page(a,rows,stats):
    def options(items):
        return ''.join(f'<option value="{k}">{escape(v)}</option>' for k,v in items)
    js=(ROOT/'reader.js').read_text()
    data=dict(rows=rows,docs=a['docs'],pin=a['pin'])
    table=''
    for k,name in NAMES.items():
        s=summarize([r for r in rows if r['kind']==k])
        table+=f"<tr><th>{name}</th><td>{s['n']}</td><td>{s['positive']}</td><td>{s['tp']+s['fp']}</td><td>{s['fp']}</td></tr>"
    c,g=stats['constructed'],stats['generated']
    fields=dict(JS=js,HASH=base64.b64encode(hashlib.sha256(js.encode()).digest()).decode(),
                DATA=json.dumps(data,ensure_ascii=False).replace('<',r'\u003c'),
                DOCS=options(enumerate(d['topic'] for d in a['docs'])),KINDS=options(NAMES.items()),
                TABLE=table,PLAN=f"{REPO}/blob/{a['commit']}/psyop2/entailment/PLAN.md",
                RUN=f"{REPO}/actions/runs/{a['run']}",
                SUMMARY=f"""<p><strong>{c['tp']} of 24 supported paraphrases passed. {c['fp']} of 48 unsupported claims also passed.</strong> These 72 examples were constructed before scoring.</p><p>In a separate test with 12 newly generated claims, the reviewer marked {g['positive']} supported. The system accepted {g['tp']} supported and {g['fp']} unsupported claims.</p>""",
                NOTE=f"""Without the numeric filter, the same threshold accepted {c['raw_tp']} supported and {c['raw_fp']} unsupported constructed claims. The filter can catch new numbers but cannot tell when two numbers in the passage have traded places.</p><h2>Follow-up check for percentage swaps</h2><p>After seeing the two failures, we added a conservative check on the words preceding each percentage. On the same constructed examples it retained {c['guarded_tp']} supported claims and accepted {c['guarded_fp']} unsupported ones. This is a development result, with no independent holdout.</p><p>Both errors on generated text remained. The inflation summary inferred a fall in gas prices from a price level. The labor summary implied that protections improved when the source only says the agreement ensures them. The live Python checker includes the percentage check. The main table above always shows the original test.""")
    return re.sub('@@([A-Z]+)@@',lambda m:fields[m[1]],(ROOT/'reader.html').read_text()).encode()

def build():
    a=read()
    rows,stats=evaluate(a)
    out=BASE/'.cloudflare-dist/psyop-bench'
    out.mkdir(exist_ok=True,parents=True)
    report=page(a,rows,stats)
    (out/'entailment.html').write_bytes(report)
    names=['psyop2/entailment/'+p for p in ('PLAN.md','guard.py','score.py','report.py','reader.html','reader.js','panel.py','smoke.py','experiment.py','engine.py','results.json','run.py','README.md')]
    names+=['psyop2/lineage/detect.py','psyop2/notices/study.py','psyop2/__init__.py','atlas/__init__.py','atlas/freeform/__init__.py','atlas/freeform/run.py','atlas/freeform/study.py','atlas/pressure/__init__.py','atlas/pressure/protocol.py','tests/test_entailment.py','.github/workflows/entailment.yml']
    files={p:(BASE/p).read_bytes() for p in names}
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=['id','kind','claim','gold','status','output','guarded_status','guarded_output','raw','entailment','neutral','contradiction'])
    writer.writeheader()
    for r in rows:
        info=dict(r,**(r['scores'] or {}))
        writer.writerow({k:info.get(k) for k in writer.fieldnames})
    d=a['docs'][0]
    sample=dict(text=d['text'],url=d['url'],id=str(d['id']),sha256=d['sha256'],language='en',complete=True)
    files.update({'START.html':report,'README.md':files['psyop2/entailment/README.md'],
                  'decisions.csv':buf.getvalue().encode(),'example.jsonl':''.join(json.dumps(dict(sample,claim=r['claim']))+'\n' for r in rows[:6]).encode(),
                  'sources.json':json.dumps(a['docs'],indent=2).encode(),
                  'summary.json':json.dumps(stats,indent=2).encode()})
    files['manifest.json']=json.dumps({k:sha(v) for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'entailment.zip','w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':
    build()

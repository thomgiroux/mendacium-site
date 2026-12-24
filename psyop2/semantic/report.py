"""Build the standalone reader and reproducible evaluation kit."""
import base64, hashlib, json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from .score import ROOT, METHODS, TYPES, read, items, labels, results, summarize, sha

def table(headers,rows):
    return '<table><thead><tr>'+''.join(f'<th>{h}</th>' for h in headers)+'</tr></thead><tbody>'+''.join(
        '<tr><th>'+name+'</th>'+''.join(f'<td>{v}</td>' for v in values)+'</tr>' for name,values in rows)+'</tbody></table>'

def build():
    a=read()
    pairs=labels(a)
    inputs=list(items(a))
    preds={m:results(a,m) for m in METHODS}
    stats={m:summarize(pairs,preds[m]) for m in METHODS}
    data=[dict(d,reason=p['reason'],good=inputs[i*2]['claim'],bad=inputs[i*2+1]['claim'],
               models={m:v[i*2:i*2+2] for m,v in preds.items()})
          for i,(d,p) in enumerate(zip(a['docs'],pairs,strict=True))]
    js=(ROOT/'reader.js').read_text()
    git='https://github.com/thomgiroux/mendacium-site/'
    page=(ROOT/'reader.html').read_text()
    keys=['ranked','false_accepts','faithful_held','flagged']
    replacements=dict(JS=js,HASH=base64.b64encode(hashlib.sha256(js.encode()).digest()).decode(),
        DATA=json.dumps(data).replace('<',r'\u003c'),PLAN=git+'blob/'+a['commit']+'/psyop2/semantic/PLAN.md',
        RUN=git+'actions/runs/'+str(a['run']),
        TABLE=table(['Edit',*METHODS],[(t,[str(stats[m][t]['passed'])+'/'+str(stats[m][t]['n']) for m in METHODS]) for t in [*TYPES,'All']]),
        TOTAL=table(['System','Ranked correctly','Altered accepted','Faithful withheld','Altered flagged as conflict'],
                    [(m,[stats[m]['All'][k] for k in keys]) for m in METHODS]))
    for k,v in replacements.items():
        page=page.replace('@@'+k+'@@',v)
    out=ROOT.parents[1]/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'semantic.html').write_bytes(page.encode())
    names=['psyop2/semantic/'+n for n in 'README.md PLAN.md archive.json reader.html reader.js score.py panel.py report.py run.py'.split()]
    names+=['psyop2/__init__.py','psyop2/lineage/detect.py','psyop2/notices/study.py','psyop2/entailment/engine.py','tests/test_semantic.py','.github/workflows/semantic.yml']
    files={n:(ROOT.parents[1]/n).read_bytes() for n in names}
    def lines(rows):
        return ''.join(json.dumps(r)+'\n' for r in sorted(rows,key=lambda r:r['id'])).encode()
    files.update({'START.html':page.encode(),'README.md':files['psyop2/semantic/README.md'],
                  'items.jsonl':lines(inputs),'predictions.jsonl':lines(preds['DeBERTa'])})
    for name,obj in [('labels',pairs),('sources',a['docs']),('summary',stats),('decisions',preds)]:
        files[name+'.json']=json.dumps(obj,indent=2).encode()
    files['manifest.json']=json.dumps({k:sha(v) for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'semantic.zip','w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':
    build()

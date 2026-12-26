from .replay import ROOT,replay,summary,index,json,hashlib
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from html import escape
import base64

def build():
    data=list(replay())
    metrics=summary(data)
    options=[]
    for i,x in enumerate(data):
        x['records']=index(x['source'],x['annotations'])
        if x['arm']=='correct':
            label=escape(f"{x['lang'].upper()} · {x['topic']} · {x['claim']}")
            sel=' selected' if 'actuelle' in x['claim'] else ''
            options.append(f'<option value="{i}"{sel}>{label}</option>')
    table=''
    for arm,label in [('correct','Correct'),('swap','Reassigned'),('foil','Absent')]:
        m=metrics[arm]
        table+=f"<tr><td>{label}</td><td>{m['previous']}/96</td><td>{m['matched']}/32</td></tr>"
    js=(ROOT/'view.js').read_text()
    page=(ROOT/'template.html').read_text()
    for k,v in dict(TABLE=table,OPTIONS=''.join(options),DATA=json.dumps(data).replace('<',r'\u003c'),
                    JS=js,HASH=base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()).items():
        page=page.replace('@'+k,v)
    root=ROOT.parents[1]
    out=root/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'figures.html').write_bytes(page.encode())
    paths=[*ROOT.glob('*.*'),root/'tests/test_figures.py',root/'.github/workflows/figures.yml']
    paths.extend(ROOT.parent/'numbers'/k for k in 'guard.py run.py score.py scores.json panel.json pins.json collect.py verify.py README.md'.split())
    files={str(f.relative_to(root)):f.read_bytes() for f in paths}
    examples=[{k:x[k] for k in ('source','claim','annotations')} for x in data if 'actuelle' in x['claim']]
    examples.append(dict(source="In 2025, Delta's share was 42%.",claim="In 2025, Delta's share stood at 42%."))
    files.update({'START.html':page.encode(),'README.md':(ROOT/'README.md').read_bytes(),
                  'example.jsonl':''.join(json.dumps(x)+'\n' for x in examples).encode(),
                  'decisions.json':json.dumps(data,ensure_ascii=False,indent=2).encode(),
                  'summary.json':json.dumps(metrics,indent=2).encode()})
    files['manifest.json']=json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'figures.zip','w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)
if __name__=='__main__':build()

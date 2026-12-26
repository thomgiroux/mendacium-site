from .score import ROOT,NAMES,rows,summary,load,json
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from html import escape
import hashlib,base64

def table(cols,data):
    def row(tag,vals):
        return '<tr>'+''.join(f'<{tag}>{escape(str(x))}</{tag}>' for x in vals)+'</tr>'
    return '<table><thead>'+row('th',cols)+'</thead><tbody>'+''.join(row('td',r) for r in data)+'</tbody></table>'

def build():
    r=list(rows())
    summary95=summary(r)
    a,b,c=[],[],[]
    for m,v in summary95.items():
        c.append([NAMES[m]]+[v[k]['mixed'] for k in ['en-en','en-fr','fr-en','fr-fr']])
        for l in ('en','fr'):
            d=v[l+'-'+l]
            label=NAMES[m]+' · '+l.upper()
            a.append([label]+[d[k] for k in ['good','supported','bad','mixed','reverse']])
            b.append([label,d['mixed'],d['reverse'],d['both_high'],d['supported'],d['true_split']])
    data=load()
    links=' · '.join(f'<a href="https://huggingface.co/{v["repo"]}/tree/{v["revision"]}">{NAMES[k]}</a>' for k,v in data.items())
    links+=f' · <a href="https://github.com/thomgiroux/mendacium-site/actions/runs/{next(iter(data.values()))["run"]}">Inference</a>'
    js=(ROOT/'view.js').read_text()
    page=(ROOT/'template.html').read_text()
    sub=dict(TABLE=table(['Verifier','Detail','Both supported','Alone','Last','First'],a),
             SPLIT=table(['Verifier','Last','First','Split errors','Supported','Split supported'],b),
             CROSS=table(['Verifier','EN / EN','EN / FR','FR / EN','FR / FR'],c),
             MODELS=''.join(f'<option value="{m}">{NAMES[m]}</option>' for m in NAMES if m in data),
             OPTIONS=''.join(f'<option>{t}</option>' for t in dict.fromkeys(x['topic'] for x in r)),
             DATA=json.dumps(r).replace('<',r'\u003c'),LINKS=links,JS=js,
             HASH=base64.b64encode(hashlib.sha256(js.encode()).digest()).decode())
    for k,v in sub.items():page=page.replace('@'+k,v)
    root=ROOT.parents[1]
    out=root/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'verifiers.html').write_bytes(page.encode())
    files={str(f.relative_to(root)):f.read_bytes() for f in [*ROOT.glob('*.*'),root/'tests/test_verifiers.py',root/'.github/workflows/verifiers.yml'] if f.is_file()}
    files.update({'START.html':page.encode(),'README.md':(ROOT/'README.md').read_bytes(),
                  'decisions.json':json.dumps(r,ensure_ascii=False,indent=2).encode(),
                  'summary.json':json.dumps({str(t):summary(r,t) for t in [.5,.9,.95,.99]},indent=2).encode()})
    files['manifest.json']=json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'verifiers.zip','w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)
if __name__=='__main__':build()

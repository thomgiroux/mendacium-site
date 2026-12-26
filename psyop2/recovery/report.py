"""Build a standalone static audit and an offline replay kit."""
import hashlib,json
from html import escape as e
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from .score import ROOT,summary,results
from ..transfer.score import MODELS

def page(rows,stats):
    def card(r):
        heading=' · '.join([r['panel'].title(),r['lang'].upper(),MODELS[r['model']],r['kind'],r['state']])
        text=''.join(f'<h3>{k}</h3><p>{e(r[v])}</p>' for k,v in [('Evidence','source'),('Draft','draft'),('Proposed edit','candidate'),('Review note','note')])
        label='Clean repair' if r['clean'] else 'New distortion' if r['new_error'] else 'Usable' if r['usable'] else 'Unusable'
        return f"""<details><summary>{e(heading)}<br><b>{label}</b> · Initial rule {r['initial']} · {r['before']} → {r['after']}</summary>{text}
        <p>First pass · {e(', '.join(r['reasons']))}</p><a href="{e(r['url'])}">Original record ↗</a></details>"""
    body=''
    for p,v in stats.items():
        for lang,m in v.items():
            def shift(k):return f"{m['base'][k]} → {m['initial'][k]} → {m['status'][k]}"
            body+=f"<tr><td>{p.title()} · {lang.upper()}</td><td>{m['n']}</td><td>{shift('blocked')} of {m['clean']}</td><td>{shift('errors')} of {m['new']}</td><td>{shift('usable')}</td><td>{shift('review')}</td></tr>"
    def group(status):
        return ''.join(card(x) for x in rows if x['status']==status)
    saved=json.loads((ROOT/'scores.json').read_text())
    return (ROOT/'template.html').read_text().replace('@TABLE',body).replace('@RUN',str(saved['run'])).replace('@REV',saved['revision']).replace('@PASS',group('recover')).replace('@HOLD',group('review'))

def build():
    rows=list(results())
    stats=summary(rows)
    root=ROOT.parents[1]
    out=root/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    html=page(rows,stats).encode()
    (out/'recovery.html').write_bytes(html)
    from ..transfer.report import build as original
    if not (out/'transfer.zip').exists():original()
    with ZipFile(out/'transfer.zip') as z:
        files={n:z.read(n) for n in z.namelist() if n.startswith(('psyop2/','tests/','.github/'))}
    for f in [*ROOT.glob('*.*'),root/'tests/test_recovery.py',root/'.github/workflows/recovery.yml']:
        if f.is_file():files[str(f.relative_to(root))]=f.read_bytes()
    files.update({'START.html':html,'README.md':(ROOT/'README.md').read_bytes(),
                  'decisions.json':json.dumps(rows,indent=2,ensure_ascii=False).encode(),
                  'summary.json':json.dumps(stats,indent=2).encode()})
    files['manifest.json']=json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'recovery.zip','w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':build()

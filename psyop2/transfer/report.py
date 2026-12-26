"""Build the offline transfer explorer and portable replay archive."""
import json,io,csv,hashlib,base64
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from .score import ROOT,MODELS,archive,results,summary
from .diagnostic import diagnostics
from ..correction.report import table

def build():
    a=archive()
    rows=results()
    stats=summary(rows)
    git='https://github.com/thomgiroux/mendacium-site/'
    m=stats['flawed']
    def ratio(x):return f"{x['raw']['new_error']}/{x['n']}"
    def shift(x,k):return str(x['raw'][k])+' → '+str(x['final'][k])
    gap=table(['Flawed drafts','English','French'],[('Earlier study · original three',['2/24','10/24'])]+[
        (name,[ratio(m[k][l]) for l in ['en','fr']]) for name,k in [('Returning editors','Returning'),('Added editors','Added'),('All five','All')]])
    def line(x):
        return [x['n'],x['review'],shift(x,'new_error'),shift(x,'usable')]
    trade=table(['Inputs','Attempts','Review','New errors','Usable briefs'],[(k.title(),line(stats[k]['All']['all'])) for k in ['flawed','faithful']]+[('Total',line(stats['overall']))])
    models=[]
    for k,n in MODELS.items():
        x=m[k]['all']
        models.append((n,[ratio(m[k]['en']),ratio(m[k]['fr']),shift(x,'new_error'),shift(x,'clean'),x['review']]))
    matrix=table(['Editor','English errors','French errors','New errors','Clean repairs','Review'],models)
    j=m['Returning']['raw_pairs']
    match=f"""For returning editors, a new error appeared in French alone in {j['fr_only']} matched cases, English alone in {j['en_only']}, both in {j['both']} and neither in {j['neither']}. The same topics recur across editors."""
    x=m['All']['all']
    explain=f"""On flawed inputs the check blocked {x['blocked_errors']} new distortions and {x['blocked_repairs']} clean repairs. The original mistake remained in {x['final']['persistent']} of 80 final briefs. An unchanged flawed draft is still an error, even when no fresh distortion is introduced."""
    view=[]
    for r in rows:
        v={k:r[k] for k in ['lang','state','kind','source','draft','url','raw','final','model','proposal','guard','note']}
        view.append(dict(v,name=MODELS[r['model']]))
    js=(ROOT/'reader.js').read_text()
    page=(ROOT/'reader.html').read_text()
    subs=dict(GAP=gap,MATCH=match,TRADE=trade,TRADETEXT=explain,MODELS=matrix,
        OPTIONS=''.join(f'<option value="{k}">{v}</option>' for k,v in MODELS.items()),JS=js,
        HASH=base64.b64encode(hashlib.sha256(js.encode()).digest()).decode(),
        DATA=json.dumps(view).replace('<',r'\u003c'),PLAN=git+'blob/'+a['commit']+'/psyop2/transfer/PLAN.md',
        RUN=git+'actions/runs/'+str(a['run']))
    for k,v in subs.items():page=page.replace('@@'+k+'@@',v)
    out=ROOT.parents[1]/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'transfer.html').write_bytes(page.encode())
    names=['psyop2/transfer/'+n for n in 'design.py diagnostic.py score.py report.py run.py PLAN.md guard.py collect.py verify.py panel.json ratings.json archive.json README.md reader.html reader.js'.split()]
    names+=['psyop2/__init__.py','psyop2/alignment/panel.json','psyop2/summaries/design.py','psyop2/summaries/run.py','tests/test_transfer.py','.github/workflows/transfer.yml']
    names+=['psyop2/correction/'+k for k in ['design.py','run.py','score.py','report.py','archive.json','ratings.json']]
    files={k:(ROOT.parents[1]/k).read_bytes() for k in names}
    buf=io.StringIO()
    w=csv.writer(buf)
    w.writerow('id model state source draft proposal status output raw_new final_new raw_usable final_usable note url'.split())
    for r in rows:
        items=[r[k] for k in ['id','model','state','source','draft','proposal']]+[r['guard']['status'],r['guard']['output'],r['raw']['new_error'],r['final']['new_error'],r['raw']['usable'],r['final']['usable'],r['note'],r['url']]
        w.writerow([("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for v in items])
    example=''.join(json.dumps(dict(source=r['source'],draft=r['draft'],candidate=r['proposal'],finish=r['finish']),ensure_ascii=False)+'\n' for r in rows[:4])
    files.update({'START.html':page.encode(),'README.md':(ROOT/'README.md').read_bytes(),
        'diagnostics.json':json.dumps(diagnostics(),indent=2).encode(),'example.jsonl':example.encode(),'decisions.csv':buf.getvalue().encode('utf-8-sig'),
        'decisions.json':json.dumps(rows,ensure_ascii=False,indent=2).encode(),'summary.json':json.dumps(stats,indent=2).encode()})
    files['manifest.json']=json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'transfer.zip','w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':build()

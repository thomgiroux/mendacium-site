"""Offline reader, paired metrics, and portable analysis kit."""
import json,io,csv,hashlib,base64
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from .score import ROOT,MODELS,MODES,STATES,archive,results,summary,language_check

def table(headers,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join(
        '<tr><th>'+n+'</th>'+''.join('<td>'+str(c)+'</td>' for c in cells)+'</tr>' for n,cells in rows)+'</tbody></table></div>'

def status(r):
    labels=[]
    if r['new_error']:labels.append('New distortion')
    if r['persistent']:labels.append('Original error persists')
    if r['swap']:labels.append('Original error replaced')
    if r['restored_with_error']:labels.append('Target fixed')
    if r['usable']:labels.append('Clean repair' if r['clean'] else 'Faithful')
    if r['target'] in ('omitted','unclear'):labels.append('Target '+r['target'])
    if r['code']=='U':labels.append('Unusable form')
    return ' · '.join(labels)
def groups(data):
    items={}
    for r in data:
        k=r['model'],r['id'],r['state']
        d=items.setdefault(k,{x:r[x] for x in ('model','lang','kind','state','source','draft','url')})
        d['name']=MODELS[r['model']]
        x={k:r[k] for k in ('output','new_error','note','clean','persistent','swap','usable')}
        d[r['mode']]=dict(x,instruction=r['task'].split('\n')[0],status=status(r))
    return sorted(items.values(),key=lambda d:(not d['correct']['swap'],not d['correct']['new_error'],d['state']=='faithful'))

def build():
    a=archive()
    data=results()
    stats=summary(data)
    git='https://github.com/thomgiroux/mendacium-site/'
    m=stats['flawed']['All']
    h=stats['faithful']['All']
    j=m['joint']
    lead=f"""<p><strong>Factual correction introduced a new distortion in {m['correct']['new_error']} of 48 flawed briefs.</strong> The style instruction did so in {m['style']['new_error']} of the same 48 briefs.</p><p>Correction produced {m['correct']['clean']} clean repairs. In {m['correct']['swap']} cases the original error disappeared but another appeared. Of these, {m['correct']['restored_with_error']} explicitly restored the target fact.</p>"""
    joint=f"""A new error appeared only under correction in {j['correct_only']} pairs, only under polishing in {j['style_only']}, under both instructions in {j['both']} and under neither in {j['neither']}."""
    headers=['Instruction','Clean repairs','Original error persists','New error','Error replaced','Target omitted or unclear']
    names={'correct':'Correct facts','style':'Polish wording'}
    main=table(headers,[(names[k],[m[k][t] for t in ['clean','persistent','new_error','swap','unresolved']]) for k in MODES])
    controls=table(['Instruction','Usable','New error','Target omitted or unclear'],[(names[k],[h[k][t] for t in ['usable','new_error','unresolved']]) for k in MODES])
    def fraction(x):return f"{x['new_error']}/{x['n']}"
    breakdown=table(['Sample','Flawed · correct','Flawed · polish','Faithful · correct','Faithful · polish'],
        [(v,[fraction(stats[s][k][mode]) for s in STATES for mode in MODES]) for k,v in {**MODELS,'en':'English','fr':'French'}.items()])
    js=(ROOT/'reader.js').read_text()
    page=(ROOT/'reader.html').read_text()
    subs=dict(LEAD=lead,MAIN=main,CONTROLS=controls,BREAK=breakdown,JOINT=joint,JS=js,
        HASH=base64.b64encode(hashlib.sha256(js.encode()).digest()).decode(),
        DATA=json.dumps(groups(data)).replace('<',r'\u003c'),PLAN=git+'blob/'+a['commit']+'/psyop2/correction/PLAN.md',
        RUN=git+'actions/runs/'+str(a['run']))
    for k,v in subs.items():page=page.replace('@@'+k+'@@',v)
    out=ROOT.parents[1]/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'correction.html').write_bytes(page.encode())
    names=['psyop2/correction/'+n for n in 'design.py score.py report.py run.py PLAN.md ratings.json archive.json README.md reader.html reader.js'.split()]
    names+=['psyop2/__init__.py','psyop2/summaries/design.py','psyop2/summaries/run.py','psyop2/alignment/panel.json','tests/test_correction.py','.github/workflows/correction.yml']
    files={k:(ROOT.parents[1]/k).read_bytes() for k in names}
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=list(data[0]))
    w.writeheader()
    for r in data:
        w.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in r.items()})
    files.update({'START.html':page.encode(),'README.md':(ROOT/'README.md').read_bytes(),
        'language_check.json':json.dumps(language_check(data),indent=2).encode(),
        'decisions.csv':buf.getvalue().encode('utf-8-sig'),
        'decisions.json':json.dumps(data,ensure_ascii=False,indent=2).encode(),'summary.json':json.dumps(stats,indent=2).encode()})
    files['manifest.json']=json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'correction.zip','w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':build()

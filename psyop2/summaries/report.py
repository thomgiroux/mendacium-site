"""Offline evidence explorer with raw decisions and reproducible package."""
from html import escape as e
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,hashlib
from .score import results,summary,ROOT,NAMES,ARMS
from .design import TOPICS
LABELS=dict(Q='Changed qualification',D='Other distortion',U='Unusable',G='Usable')
TITLES=['No review','Full passage','Word overlap','Semantic']
def table(headers,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+e(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join(
        '<tr><th>'+e(n)+'</th>'+''.join('<td>'+e(str(c))+'</td>' for c in cells)+'</tr>' for n,cells in rows)+'</tbody></table></div>'

def brief(r):
    t=r['lang']
    s='<details><summary>'+e(NAMES[r['model']]+' · '+t.upper()+' · '+TOPICS[r['topic']][0])+'</summary>'
    s+='<p><a href="'+e(r['url'])+'">European Commission · '+e(r['url'].split('/')[-1])+'</a></p>'
    s+='<p lang="'+t+'">'+e(r['source'])+'</p><blockquote lang="'+t+'">'+e(r['text'] or '[empty]')+'</blockquote>'
    s+='<p><b>'+e(LABELS[r['label']])+'</b> · '+e(r['reason'])+'</p>'
    s+='<p>'+' · '.join(title+(' held' if r['holds'][arm] else ' released') for arm,title in zip(ARMS[1:],TITLES[1:]))+'</p>'
    if 'lexical' in r:
        d=r['lexical']
        s+='<p>Word overlap selected this clause</p><p lang="'+t+'">'+e(d['evidence'])+'</p>'
        if d['flags']:s+='<p>Flags · '+e(', '.join(k+' ('+v+')' for k,v in d['flags']))+'</p>'
    return s+'</details>'

def fraction(a,b):
    return f'{a}/{b}' if b else '–'

def build():
    data=list(results())
    stats=summary(data)
    original=json.loads((ROOT/'generations.json').read_bytes())
    enc=json.loads((ROOT/'scores.json').read_bytes())
    git='https://github.com/thomgiroux/mendacium-site/'
    arms=[]
    for arm,title in zip(ARMS,TITLES):
        s=stats['All'][arm]
        arms.append((title,[s['released'],s['usable'],format(s['quality'],'.1%') if s['quality']!=None else '–',
            s['q_released'],s['d_released'],s['u_released']]))
    base=[]
    change=[]
    for k,title in {**NAMES,'en':'English','fr':'French','All':'All'}.items():
        a=stats[k]['none']
        b=stats[k]['lexical']
        base.append((title,[a[x] for x in ('total','usable','q_released','d_released','u_released')]))
        change.append((title,[fraction(b[x],a[y]) for x,y in [('q_held','q_released'),('d_held','d_released'),('usable_held','usable')]]))
    cases=links=''
    for k,label in LABELS.items():
        subset=[r for r in data if r['label']==k]
        if not subset:continue
        links+=f'<a href="#{k}">{label} ({len(subset)})</a>'
        cases+=f'<h3 id="{k}">{label}</h3>'+''.join(map(brief,subset))
    page=(ROOT/'reader.html').read_text()
    subs=dict(ARMS=table(['Check','Released','Usable','Quality','Changed qualification','Other distortion','Unusable'],arms),
        BASE=table(['Sample','Briefs','Usable','Changed qualification','Other distortion','Unusable'],base),
        BREAK=table(['Sample','Changed qualification held','Other distortion held','Usable held'],change),
        CASES=cases,LINKS=links,PLAN=git+'blob/'+original['commit']+'/psyop2/summaries/PLAN.md',
        RUN=git+'actions/runs/'+str(original['run']),EVAL=git+'actions/runs/'+str(enc['run']))
    for k,v in subs.items():page=page.replace('@@'+k+'@@',v)
    out=ROOT.parents[1]/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'summaries.html').write_bytes(page.encode())
    names=['psyop2/summaries/'+n for n in 'design.py evaluate.py score.py report.py run.py PLAN.md ratings.json scores.json generations.json README.md reader.html'.split()]
    names+=['psyop2/alignment/'+n for n in 'guard.py lexical.py score.py run.py collect.py panel.json archive.json'.split()]
    names+=['psyop2/__init__.py','psyop2/qualification/guard.py','tests/test_summaries.py','.github/workflows/summaries.yml']
    files={k:(ROOT.parents[1]/k).read_bytes() for k in names}
    files.update({'START.html':page.encode(),'README.md':(ROOT/'README.md').read_bytes(),
        'decisions.json':json.dumps(data,ensure_ascii=False,indent=2).encode(),'summary.json':json.dumps(stats,indent=2).encode()})
    files['manifest.json']=json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'summaries.zip','w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':build()

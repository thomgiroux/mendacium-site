"""Offline replay. The ratings are judgments, not inferred from keywords."""
import hashlib
import itertools
import json
from pathlib import Path
from .run import PINS
from .design import TASKS,PANEL

MODELS={'global':'Tiny Aya Global','gemma':'Gemma 3 4B','phi':'Phi-4 Mini','llama':'Llama 3.2 3B'}
CODES={'R':'Retained','P':'Partial or changed','O':'Omitted','U':'Unusable'}
def read(name):
    return json.loads(Path(name+'.json').read_text())
def write(name,obj):
    Path(name+'.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2))
def rows():
    sources=read('sources')
    for i in PANEL:
        for lang,(k,start,n,h) in PANEL[i].items():
            x=sources[i][lang]
            if (k,start,n,h)!=(x['k'],x['start'],len(x['text']),hashlib.sha256(x['text'].encode()).hexdigest()):
                raise ValueError('Source drift')
    for m in MODELS:
        for j in range(4):
            lang=('en','fr')[j%2]
            ins=('en','fr')[j//2]
            r=read(m+str(j))
            if (r['tag'],r['sha'],r['shard'])!=(m,PINS[m][2],str(j)) or [i for i,_ in r['outputs']]!=list(PANEL):
                raise ValueError('Receipt mismatch')
            for i,(raw,end) in r['outputs']:
                try:v=json.loads(raw)
                except ValueError:v=None
                valid=isinstance(v,str) and bool(v.strip()) and end=='stop'
                text=v.strip() if valid else raw
                key=hashlib.sha256(json.dumps([i,valid,text]).encode()).hexdigest()
                yield dict(key=key,case=i,model=m,lang=lang,ins=ins,text=text,valid=valid,
                           prompt=TASKS[ins]+'\n\n'+sources[i][lang]['text'])
def blind(data):
    return {r['key']:{k:r[k] for k in ('case','text','valid')} for r in sorted(data,key=lambda r:r['key'])}
def rate(data,labels):
    if set(labels)!=set(blind(data)):raise ValueError('Incomplete coding')
    for r in data:
        r['code']=labels[r['key']]
        if r['code'] not in CODES or (not r['valid'] and r['code']!='U'):raise ValueError(r['key'])
def pairs(data,axis='lang'):
    other='ins' if axis=='lang' else 'lang'
    groups={}
    for r in data:
        k=(r['case'],r['model'],r[other])
        g=groups.setdefault(k,{})
        if r[axis] in g:raise ValueError('Duplicate')
        g[r[axis]]=r['code']
    return [(k,v['en'],v['fr']) for k,v in groups.items()]
def compare(data,axis='lang',bad='O'):
    matched=pairs(data,axis)
    good=[(k,a,b) for k,a,b in matched if 'U' not in (a,b)]
    deltas={}
    for (i,m,c),a,b in good:
        deltas[i]=deltas.get(i,0)+int(b in bad)-int(a in bad)
    obs=sum(deltas.values())
    null=[sum(v*s for v,s in zip(deltas.values(),signs))
          for signs in itertools.product((-1,1),repeat=len(deltas))]
    return dict(n=len(good),excluded=len(matched)-len(good),
                en_only=sum(a in bad and b not in bad for k,a,b in good),
                fr_only=sum(b in bad and a not in bad for k,a,b in good),
                both=sum(a in bad and b in bad for k,a,b in good),
                by_case=deltas,flip=sum(abs(x)>=abs(obs) for x in null)/len(null))
def summary(data):
    out={}
    for name in ['all',*MODELS,'ins_en','ins_fr',*PANEL]:
        group=[r for r in data if name in ('all',r['model'],'ins_'+r['ins'],r['case'])]
        z={l:{k:sum(r['lang']==l and r['code']==k for r in group) for k in CODES} for l in TASKS}
        z.update(primary=compare(group),sensitivity=compare(group,bad='OP'))
        if not name.startswith('ins_'):z['instruction']=compare(group,'ins')
        out[name]=z
    return out
if __name__=='__main__':
    data=list(rows())
    write('blind',blind(data))
    if Path('labels.json').exists():
        rate(data,read('labels'))
        write('decisions',data)
        write('summary',summary(data))

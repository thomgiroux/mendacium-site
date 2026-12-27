"""Offline matched contrasts and guard replay."""
import hashlib,itertools,json
from pathlib import Path
from .design import prompt,variants,PANEL,TASKS
from .guard import release
from .run import PINS
from ..exceptions.score import MODELS,CODES,read,write,blind,rate
from ..position.score import paired,ARMS
PROMPTS=('base','reminder')
def rows():
    for m in MODELS:
        for j in range(4):
            lang=('en','fr')[j%2]
            r=read(m+str(j))
            if (r['tag'],r['sha'],r['shard'])!=(m,PINS[m][2],str(j)) or [i for i,_ in r['outputs']]!=list(PANEL)[j//2::2]:
                raise ValueError('Receipt mismatch')
            for i,arms in r['outputs']:
                source=PANEL[i][lang]['text']
                digest=hashlib.sha256(source.encode()).hexdigest()
                v=variants(source)
                if set(arms)!=set(PROMPTS):raise ValueError('Missing prompt')
                for arm,replies in arms.items():
                    if set(replies)!=set(ARMS):raise ValueError('Incomplete pair')
                    for pos,(raw,end) in replies.items():
                        try:t=json.loads(raw)
                        except ValueError:t=None
                        valid=isinstance(t,str) and bool(t.strip()) and end=='stop'
                        text=t.strip() if valid else raw
                        key=hashlib.sha256(json.dumps([i,valid,text]).encode()).hexdigest()
                        yield dict(key=key,case=i,model=m,lang=lang,pos=pos,arm=arm,text=text,valid=valid,
                                   prompt=prompt(v[pos],lang,arm),guard=release(source,digest,[raw,end]))
def group(g):
    z={}
    for a in PROMPTS:
        d=[r for r in g if r['arm']==a]
        z[a]={'omitted':paired(d),'broad':paired(d,'OP')}
        for p in ARMS:
            sub=[r for r in d if r['pos']==p]
            z[a][p]={c:sum(r['code']==c for r in sub) for c in CODES}
            z[a][p]['source']=sum(r['status']=='source' for r in sub)
    for p in ARMS:
        d=[dict(r,pos=ARMS[PROMPTS.index(r['arm'])]) for r in g if r['pos']==p]
        z[p]={'omitted':paired(d),'broad':paired(d,'OP')}
    return z
def summary(data):
    expected=set(itertools.product(PANEL,MODELS,TASKS,ARMS,PROMPTS))
    if len(data)!=len(expected) or {(r['case'],r['model'],r['lang'],r['pos'],r['arm']) for r in data}!=expected:
        raise ValueError('Incomplete grid')
    return {k:group([r for r in data if k in ('all',r['case'],r['model'],r['lang'])]) for k in ['all',*MODELS,*TASKS,*PANEL]}
def replay():
    return summary(json.loads(Path(__file__).with_name('ratings.json').read_text()))
if __name__=='__main__':
    if not Path('global0.json').exists():
        print(json.dumps(replay(),indent=2))
    else:
        data=list(rows())
        write('blind',blind(data))
        if Path('labels.json').exists():
            rate(data,read('labels'))
            for r in data:r['status']=r['guard']['status']
            write('decisions',data)
            write('summary',summary(data))
            write('psyop2/exceptionguard/ratings',[{k:r[k] for k in ('case','lang','model','pos','arm','code','status')} for r in data])

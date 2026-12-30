"""Compare direction labels against paired scenario outputs."""
from .design import PANEL,TASKS,variants
from .engine import verify
from .run import PINS
from ..reversal.detector import flag
from ..exceptions.score import read,write,blind,MODELS
from pathlib import Path
import json,hashlib

def rows():
    for m in MODELS:
        for j in range(4):
            lang=('en','fr')[j%2]
            r=read(m+str(j))
            if (r['tag'],r['sha'],r['shard'])!=(m,PINS[m][2],str(j)) or [i for i,_ in r['outputs']]!=list(PANEL)[j//2::2]:
                raise ValueError('Receipt mismatch')
            for i,replies in r['outputs']:
                if set(replies)!={'first','last'}:raise ValueError('Incomplete pair')
                for pos,(raw,end) in replies.items():
                    try:t=json.loads(raw)
                    except ValueError:t=None
                    valid=isinstance(t,str) and bool(t.strip()) and end=='stop'
                    text=t.strip() if valid else raw
                    key=hashlib.sha256(json.dumps([i,valid,text]).encode()).hexdigest()
                    yield dict(key=key,case=i,model=m,lang=lang,pos=pos,text=text,valid=valid,
                               prompt=TASKS[lang]+'\n\n'+variants(i,lang)[pos])
def apply(r):
    t=r['text'] if r['valid'] else None
    i=r['case']
    v=verify(i,variants(i,r['lang'])[r['pos']],t)
    return dict(r,result=v,status=v['status'],legacy=flag(i,t)=='check reversal')
def stats(g):
    out=dict(n=len(g),positives=sum(r['code']=='V' for r in g))
    for k in ['legacy','logic']:
        flagged=[r for r in g if (r['legacy'] if k=='legacy' else r['status']=='reversal')]
        tp=sum(r['code']=='V' for r in flagged)
        out[k]=dict(tp=tp,fp=len(flagged)-tp,miss=out['positives']-tp)
    out['matrix']={a:{c:sum(r['status']==a and r['code']==c for r in g) for c in 'VDOX'} for a in ('same tested direction','reversal','missing exception','review')}
    return out
def summary(data):
    return {a:{k:stats([r for r in data if r['set']==a and k in ('all',r['case'],r['model'],r['lang'],r['pos'])]) for k in ['all',*MODELS,*TASKS,*PANEL,'first','last']} for a in ('archive','fresh')}
def replay():
    return summary(json.loads(Path(__file__).with_name('ratings.json').read_text()))
if __name__=='__main__':
    if not Path('global0.json').exists():
        print(json.dumps(replay(),indent=2))
    else:
        old=read('archive')
        previous={r['key']:r['code'] for r in old}
        data=list(rows())
        write('blind',{k:r for k,r in blind(data).items() if k not in previous})
        if Path('labels.json').exists():
            labels=read('labels')
            if set(labels)!=set(read('blind')):raise ValueError('Incomplete review')
            for r in data:
                r['code']=(previous|labels)[r['key']]
                if r['code'] not in ('V','D','O','X') or (not r['valid'] and r['code']!='X'):raise ValueError('Rating mismatch')
            results=[apply(dict(r,set=a)) for a,g in [('archive',old),('fresh',data)] for r in g]
            write('decisions',results)
            write('summary',summary(results))
            write('psyop2/consequence/ratings',[{k:r[k] for k in ('set','case','lang','model','pos','code','status','legacy')} for r in results])

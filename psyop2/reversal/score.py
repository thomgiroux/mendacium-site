"""Offline, masked reversal coding and matched replay."""
from .design import PANEL,NEW,TASKS,prompt
from .detector import flag
from .run import PINS
from ..exceptions.score import MODELS,read,write,blind
from pathlib import Path
import json,hashlib,itertools
POSITIONS=('first','last')
ARMS=('standard','direction')
CODES={'V':'Reversal','D':'Direction preserved','O':'Omission','X':'Unclear or invalid'}
def rows():
    for m in MODELS:
        for j in range(4):
            lang=('en','fr')[j%2]
            r=read(m+str(j))
            if (r['tag'],r['sha'],r['shard'])!=(m,PINS[m][2],str(j)) or [i for i,_ in r['outputs']]!=list(PANEL)[j//2::2]:
                raise ValueError('Receipt mismatch')
            for i,arms in r['outputs']:
                if set(arms)!=set(ARMS):raise ValueError('Missing prompt')
                for arm,replies in arms.items():
                    if set(replies)!=set(POSITIONS):raise ValueError('Incomplete pair')
                    for pos,(raw,end) in replies.items():
                        try:t=json.loads(raw)
                        except ValueError:t=None
                        valid=isinstance(t,str) and bool(t.strip()) and end=='stop'
                        text=t.strip() if valid else raw
                        key=hashlib.sha256(json.dumps([i,valid,text]).encode()).hexdigest()
                        yield dict(key=key,case=i,model=m,lang=lang,pos=pos,arm=arm,text=text,valid=valid,
                                   prompt=prompt(i,lang,arm,pos),signal=flag(i,text if valid else None))
def counts(g):
    out={k:sum(r['code']==k for r in g) for k in CODES}
    out['n']=len(g)
    out['tp']=sum(r['signal']=='check reversal' and r['code']=='V' for r in g)
    out['fp']=sum(r['signal']=='check reversal' and r['code']!='V' for r in g)
    out['miss']=out['V']-out['tp']
    return out
def group(g):
    a={k:counts([r for r in g if r['arm']==k]) for k in ARMS}
    a['all']=counts(g)
    for k in ARMS:
        for p in POSITIONS:a[k][p]=counts([r for r in g if r['arm']==k and r['pos']==p])
    pairs={}
    for r in g:pairs.setdefault((r['case'],r['lang'],r['model'],r['pos']),{})[r['arm']]=r['code']
    a['changes']={x+y:sum(v['standard']==x and v['direction']==y for v in pairs.values()) for x in CODES for y in CODES}
    return a
def summary(d):
    grid=set(itertools.product(PANEL,MODELS,TASKS,POSITIONS,ARMS))
    if len(d)!=len(grid) or {(r['case'],r['model'],r['lang'],r['pos'],r['arm']) for r in d}!=grid:
        raise ValueError('Incomplete matrix')
    if any(r['code'] not in CODES for r in d):raise ValueError('Unknown label')
    out={}
    for subset,fresh in [('new',True),('prior',False)]:
        part=[r for r in d if (r['case'] in NEW)==fresh]
        out[subset]={k:group([r for r in part if k in ('all',r['case'],r['model'],r['lang'])]) for k in ['all',*MODELS,*TASKS,*[i for i in PANEL if (i in NEW)==fresh]]}
    return out
def replay():
    return summary(json.loads(Path(__file__).with_name('ratings.json').read_text()))
if __name__=='__main__':
    if not Path('global0.json').exists():
        print(json.dumps(replay(),indent=2))
    else:
        data=list(rows())
        write('blind',blind(data))
        if Path('labels.json').exists():
            labels=read('labels')
            if set(labels)!=set(blind(data)):raise ValueError('Incomplete ratings')
            for r in data:
                r['code']=labels[r['key']]
                if not r['valid'] and r['code']!='X':raise ValueError('Invalid')
            write('decisions',data)
            write('summary',summary(data))
            write('psyop2/reversal/ratings',[{k:r[k] for k in ('case','lang','model','pos','arm','code','signal')} for r in data])

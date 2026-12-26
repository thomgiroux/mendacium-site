"""Offline analysis. Ratings are keyed by occurrence and recovered meaning, never arm."""
from .parse import parse,copied
import json
from pathlib import Path
from itertools import product
ROOT=Path(__file__).resolve().parents[2]
MODELS={'global':'Tiny Aya Global','gemma':'Gemma 3 4B','q15':'Qwen2.5 1.5B'}
ARMS=['array','named','grammar']
def read(name):return json.loads((ROOT/(name+'.json')).read_text())
def rows():
    panel,runs,labels=map(read,['panel','runs','labels'])
    keys=set(product(panel,MODELS,ARMS))
    if len(runs)!=len(keys) or {(x['id'],x['model'],x['arm']) for x in runs}!=keys:raise ValueError('Incomplete or duplicate cell')
    for x in runs:
        i=x['id']
        doc,n=i.split('/')
        strict,v=parse(x['reply'],x['arm'])
        k=json.dumps([i,v],ensure_ascii=False)
        result=labels[k] if v else False
        if type(result)!=bool:raise ValueError('Unrated triple')
        yield dict(x,lang=doc[-2:],extra=int(n)>=6,strict=strict,semantic=result,values=v,
                   copied=copied(v,panel[i]['statement']),both=strict and result)
def group(r):
    return dict(n=len(r),**{k:sum(x[k] for x in r) for k in ['strict','semantic','copied','both']})
def contrast(a,b):
    base={x['id']:x['semantic'] for x in a}
    if set(base)!={x['id'] for x in b}:raise ValueError('Unpaired comparison')
    return dict(gain=sum(x['semantic'] and not base[x['id']] for x in b),
                loss=sum(not x['semantic'] and base[x['id']] for x in b))
def summary():
    data=list(rows())
    out={}
    for m in MODELS:
        def select(a):return [x for x in data if x['model']==m and x['arm']==a and not x['extra']]
        out[m]={}
        for a in ARMS:
            r=select(a)
            out[m][a]=dict(group(r),en=group([x for x in r if x['lang']=='en'])['semantic'],
                 fr=group([x for x in r if x['lang']=='fr'])['semantic'],
                 extra=group([x for x in data if x['model']==m and x['arm']==a and x['extra']]),
                 vs_original=contrast(select('array'),r),vs_named=contrast(select('named'),r),
                 sensitivity=group([x for x in r if not x['id'].startswith('13_684en/') and not x['id'].startswith('15_5614en/0') and not x['id'].startswith('15_5614fr/0')]))
    return out
if __name__=='__main__':print(json.dumps(summary(),indent=2))

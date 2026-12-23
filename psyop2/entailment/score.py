"""Recompute decisions from the saved logits-derived scores without inference."""
import json
from .engine import ROOT,MODEL,sha,THRESHOLD
from .guard import check
from .panel import CASES,cases
from .experiment import prompt,url
from .run import PINS

HASH='72e08426e1684e12c008984eb371bd0f207bea252b729b78401bf81a84fdf76b'

def read():
    raw=(ROOT/'results.json').read_bytes()
    if sha(raw)!=HASH:
        raise ValueError('Archive digest mismatch')
    return json.loads(raw)

def summarize(rows):
    passes=[r for r in rows if r['status']=='supported']
    return dict(guarded_tp=sum(r['gold'] and r['guarded_status']=='supported' for r in rows),
        guarded_fp=sum(not r['gold'] and r['guarded_status']=='supported' for r in rows),
        n=len(rows),positive=sum(r['gold'] for r in rows),
        tp=sum(r['gold'] for r in passes),fp=sum(not r['gold'] for r in passes),
        held=len(rows)-len(passes),conflicts=sum(r['status']=='contradiction' for r in rows),
        raw_tp=sum(r['raw'] and r['gold'] for r in rows),
        raw_fp=sum(r['raw'] and not r['gold'] for r in rows))

def evaluate(a):
    docs=a['docs']
    if a['pin']['model']!=MODEL or a['weights']!=PINS['global'][2]:
        raise ValueError('Model mismatch')
    for d,spec in zip(docs,CASES,strict=True):
        i=202400000+spec[0]
        if d['id']!=i or d['url']!=url(i) or d['sha256']!=sha(d['text'].encode()) or not d['text'].endswith(spec[3]):
            raise ValueError('Record mismatch')
    if [r['index'] for r in a['generated']]!=list(range(len(docs))):
        raise ValueError('Missing generation')
    out=[]
    for r,(h,scores) in zip(cases(docs)+a['generated'],a['results'],strict=True):
        d=docs[r['index']]
        if r['kind']=='generated' and sha(prompt(d['text']).encode())!=r['prompt']:
            raise ValueError('Prompt mismatch')
        if h!=sha(json.dumps([d['text'],r['claim']]).encode()):
            raise ValueError('Pair mismatch')
        row=dict(text=d['text'],id=str(d['id']),url=d['url'],sha256=d['sha256'],
                 language='en',claim=r['claim'],complete=r.get('end','stop')=='stop')
        result=check(row,lambda p,c:scores)
        out.append(dict(**r,id=d['id'],status=result['initial_status'],output=r['claim'] if result['initial_status']=='supported' else None,
                        guarded_status=result['status'],guarded_output=result['output'],
                        scores=result['scores'],raw=bool(scores and scores[1]>=THRESHOLD and row['complete'])))
    return out,{k:summarize([r for r in out if (r['kind']=='generated')==(k=='generated')])
                for k in ('constructed','generated')}

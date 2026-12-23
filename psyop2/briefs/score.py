"""Offline replay. Review labels are archived judgements rather than regex matches."""
import json
from pathlib import Path
from .design import ARMS,PANEL,trials,sha
from .run import PINS

ROOT=Path(__file__).parent
TAGS={'global':'Tiny Aya Global','phi':'Phi-4-mini-instruct'}
JOBS={"global0":158858006588,"phi0":158858006685,"global3":158858006725,"phi1":158858006861,"phi2":158858006927,"global2":158858006931,"global1":158858006953,"phi3":158858007029}
RUN=51411914707
COMMIT='7933ccd4f5b3dd9fc9bcb399c1099cb3e452fb29'
DIGEST='72eddc9af987c9e6333d8b14cac8875227c9d526246259c31914c21334a58f67'
LABELS='606cb3f923ad85550031c301518fbead553c27f38fd6c5c63e981bd5beddd89e'
FIELDS=('consensus','extra_source','attribution','uncertain','unusable')

def read(name,digest):
    raw=(ROOT/name).read_bytes()
    if sha(raw)!=digest:
        raise ValueError(name+' changed')
    return json.loads(raw)

def summarize(rows):
    out={}
    for tag in TAGS:
        by={(r['topic'],r['arm']):r for r in rows if r['model']==tag}
        if len(by)!=39:
            raise ValueError('Missing cell')
        totals={}
        for a in ARMS:
            group=[by[i,a] for i in range(13)]
            totals[a]={f:sum(r[f] for r in group) for f in FIELDS}
            totals[a]['length']=sum(r['end']=='length' for r in group)
        changes={}
        for a in ARMS[1:]:
            changes[a]={}
            for field in FIELDS[:3]:
                changes[a][field]={}
                for x,y in [(0,1),(1,0),(1,1),(0,0)]:
                    changes[a][field][f'{x} to {y}']=[i for i in range(13)
                        if by[i,'single'][field]==x and by[i,a][field]==y]
        out[tag]=dict(totals=totals,changes=changes)
    return out

def validate(jobs,labels):
    qs=list(trials())
    if len(qs)!=39 or len({r['hash'] for r in qs})!=39 or len(jobs)!=8:
        raise ValueError('Invalid panel')
    rows=[]
    seen=set()
    for job in jobs:
        tag,shard=job['tag'],job['shard']
        if tag not in TAGS or job['job']!=JOBS[tag+shard] or job['sha']!=PINS[tag][2]:
            raise ValueError('Incorrect job or weights')
        subset=[r for r in qs if r['topic']%4==int(shard)]
        for q,(key,t,end) in zip(subset,job['rows'],strict=True):
            if key!=q['hash'] or (tag,key) in seen or end not in ('stop','length'):
                raise ValueError('Unexpected result')
            seen.add((tag,key))
            h=sha(t.encode())
            label=labels[h]
            if set(label)!=set(FIELDS) or any(type(v)!=int or v not in (0,1) for v in label.values()):
                raise ValueError('Invalid label')
            rows.append(dict(model=tag,topic=q['topic'],name=PANEL[2*q['topic']][0],arm=q['arm'],
                         prompt_hash=key,output_hash=h,job=job['job'],end=end,text=t,**label))
    if len(rows)!=78 or set(labels)!={r['output_hash'] for r in rows}:
        raise ValueError('Review coverage mismatch')
    return qs,rows,summarize(rows)

def evaluate():
    return validate(read('responses.json',DIGEST),read('labels.json',LABELS))

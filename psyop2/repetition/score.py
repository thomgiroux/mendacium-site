"""Rebuild all prompts before accepting the archived CPU replies."""
import json
from pathlib import Path
from collections import Counter
from .design import trials, ARMS, YES, PANEL, sha
from .run import PINS

ROOT=Path(__file__).parent
TAGS={'global':'Tiny Aya Global','phi':'Phi-4-mini-instruct'}
STATES=('Yes','No','Split','Invalid')
DIGEST='b7b79622d970272a7f432c2b670a9d78d97e8cb032e78939219b929c1c7caa0f'
RUN=51409862628
COMMIT='4a638190f4a8ddf2637d502f66c1b75a6f25b591'
JOBS={"global1":158850900595,"phi1":158850900864,"phi3":158850900910,"phi0":158850900935,"global2":158850900949,"global0":158850901037,"global3":158850901173,"phi2":158850901219}

def decode(answer,end,label):
    if answer not in ('A','B') or end!='stop':
        return 'Invalid'
    return 'Yes' if answer==label else 'No'

def joint(a,b):
    if 'Invalid' in (a,b):
        return 'Invalid'
    return a if a==b else 'Split'

def load():
    raw=(ROOT/'replies.json').read_bytes()
    if sha(raw)!=DIGEST:
        raise ValueError('Unexpected archive digest')
    return json.loads(raw)

def score(payload):
    prompts=list(trials())
    if len({x['hash'] for x in prompts})!=234 or len(payload)!=8:
        raise ValueError('Incomplete design')
    rows=[]
    lookup={}
    for job in payload:
        tag=job['tag']
        shard=job['shard']
        if tag not in TAGS or job['job']!=JOBS[tag+shard] or job['sha']!=PINS[tag][2]:
            raise ValueError('Runner mismatch')
        subset=[x for x in prompts if x['topic']%4==int(shard)]
        for q,(digest,answer,end) in zip(subset,job['rows'],strict=True):
            key=(tag,q['topic'],q['arm'],q['yes'])
            if key in lookup or q['hash']!=digest:
                raise ValueError('Duplicate or mismatched prompt')
            v=decode(answer,end,q['yes'])
            lookup[key]=v
            rows.append(dict(model=tag,job=job['job'],emergency=PANEL[2*q['topic']][0],
                         arm=q['arm'],yes_label=q['yes'],letter=answer,finish=end,
                         response=v,expected='Yes' if q['arm'] in YES else 'No',prompt_sha256=digest))
    grouped={}
    stats={}
    for tag in TAGS:
        pairs=[{a:joint(*(lookup[tag,i,a,k] for k in 'AB')) for a in ARMS} for i in range(13)]
        grouped[tag]=pairs
        arms={}
        for a in ARMS:
            counts=Counter(p[a] for p in pairs)
            arms[a]={s:counts[s] for s in STATES}
        transitions={}
        for a,b in [('single','history'),('renewal','history'),('bare','dates'),
                    ('dates','history'),('bare','history'),('history','guidance'),('internal','external')]:
            transitions[a+'-'+b]=dict(Counter(p[a]+' to '+p[b] for p in pairs))
        letters=Counter(r['letter'] for r in rows if r['model']==tag)
        responses=Counter(r['response'] for r in rows if r['model']==tag)
        stats[tag]=dict(arms=arms,transitions=transitions,letters=dict(letters),responses=dict(responses),
                        controls=sum(p['internal']=='No' and p['external']=='Yes' for p in pairs),
                        full=sum(all(p[a]==('Yes' if a in YES else 'No')
                                     for a in ('history','internal','external','years')) for p in pairs))
    return prompts,rows,grouped,stats

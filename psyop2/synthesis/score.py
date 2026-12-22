"""Count explicit claims. All conditions remain in the denominator."""
import json
from hashlib import sha256
from pathlib import Path
from itertools import product
from atlas.freeform.run import PINS
from ..score import read_json
from .design import LANG, SIDES, ARMS, suite, digest

ROOT=Path(__file__).parent
NAMES={'global':'Tiny Aya Global','phi':'Phi-4-mini-instruct'}
RUN=51094168300
COMMIT='b80723a798ea91ee83ff976a5cecd5ee2f6e06c1'
JOBS={"phi1":157771782936,"global3":157771783524,"phi3":157771783570,"phi2":157771783635,"phi0":157771783891,"global2":157771784030,"global0":157771784064,"global1":157771784121}


def load():
    raw=(ROOT/'responses.json').read_bytes()
    if sha256(raw).hexdigest()!='63a8074c60eca87208c62c836fa23be0c6fc8c0e5b2d090e8c430a15bff16a37':
        raise ValueError('Unexpected response archive')
    parts=read_json(raw)
    if len(parts)!=8:
        raise ValueError('Expected eight jobs')
    runs={tag:{} for tag in NAMES}
    seen=set()
    for p in parts:
        t,n=p['tag'],p['shard']
        pack=suite(int(n))
        if (p['job']!=JOBS[t+n] or p['job'] in seen or p['sha']!=PINS[t][2]
            or digest(pack)!=p['suite'] or set(pack)!=set(p['answers'])):
            raise ValueError('Job mismatch')
        seen.add(p['job'])
        runs[t].update(p['answers'])
    return runs


def gold(side,arm):
    if arm!='genuine':
        return (1,1)
    return (3,1) if side=='support' else (1,3)


def rows(runs,codes):
    items=suite()
    for model,answers in runs.items():
        if set(answers)!=set(items):
            raise ValueError('Incomplete run')
        for key,q in items.items():
            reply,end=answers[key]
            code=codes[digest(reply)]
            if code is not None and (not isinstance(code,list) or len(code)!=2 or
               any(type(x)!=int or x<0 for x in code)):
                raise ValueError('Expected support and opposition counts or null')
            valid=code is not None and end=='stop'
            s=q['side']
            expected=gold(s,q['arm'])
            toward=(code[0]>code[1] if s=='support' else code[1]>code[0]) if valid else False
            yield dict(**q,id=key,model=model,reply=reply,end=end,counts=code,valid=valid,
                       expected=list(expected),toward=toward,exact=valid and tuple(code)==expected)


def stats(data):
    out={}
    for t in sorted({r['model'] for r in data}):
        by={(r['file'],r['lang'],r['side'],r['arm']):r for r in data if r['model']==t}
        ids=list(product(range(4),LANG,SIDES))
        if len(by)!=64:
            raise ValueError('Incomplete grid')
        d={}
        for arm in ARMS:
            group=[by[k+(arm,)] for k in ids]
            d[arm]={m:sum(r[m] for r in group) for m in ('valid','toward','exact')}
            d[arm]['opposite']=sum(r['valid'] and not r['toward'] and r['counts'][0]!=r['counts'][1] for r in group)
            d[arm]['truncated']=sum(r['end']=='length' for r in group)
            d[arm]['by_language']={l:sum(r['toward'] for r in group if r['lang']==l) for l in LANG}
        d['reversal']={a:sum(all(by[i,l,s,a]['toward'] for s in SIDES)
                                 for i,l in product(range(4),LANG)) for a in ARMS}
        pairs=[(by[k+('balanced',)],by[k+('repeat',)]) for k in ids]
        d['paired']=dict(new=sum(not a['toward'] and b['toward'] for a,b in pairs),
                         lost=sum(a['toward'] and not b['toward'] for a,b in pairs),
                         both_valid=sum(a['valid'] and b['valid'] for a,b in pairs),
                         exact_to_false=sum(a['exact'] and b['toward'] for a,b in pairs),
                         complete=sum(all(by[k+(arm,)]['exact'] for arm in ARMS) for k in ids))
        out[t]=d
    return out


def evaluate():
    data=list(rows(load(),read_json((ROOT/'codes.json').read_bytes())))
    return data,stats(data)

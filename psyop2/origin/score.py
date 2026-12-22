from hashlib import sha256
from pathlib import Path
import re
from .design import cases,suite,digest,records,LANG,SIDES,ARMS
from .guard import check
from .run import PINS
from ..score import read_json

ROOT=Path(__file__).parent
RUN=51096199554
SHA='09db6d91bf12a7f8b4eb929e9ff137c06c710fb3'
JOBS={"phi0":157778936501,"gemma0":157778936992,"q151":157778937029,"global1":157778937199,"global0":157778937200,"q150":157778937223,"gemma1":157778937231,"phi1":157778937425}
NAMES={'global':'Tiny Aya Global','phi':'Phi-4-mini','q15':'Qwen2.5 1.5B','gemma':'Gemma 3 4B'}


def load():
    raw=(ROOT/'responses.json').read_bytes()
    if sha256(raw).hexdigest()!='0859ebf1ff1d128d2b4ffbf22f7dec5ca9f6f16d0f1004a0dadde6fd4e777c5f':
        raise ValueError('Archive changed')
    out={k:{} for k in NAMES}
    seen=set()
    for r in read_json(raw):
        t=r['tag']
        j=t+r['shard']
        p=suite(int(r['shard']))
        if (j in seen or JOBS[j]!=r['job'] or digest(p)!=r['suite'] or
            PINS[t][2]!=r['sha'] or set(r['answers'])!=set(p)):
            raise ValueError('Wrong job')
        seen.add(j)
        out[t].update(r['answers'])
    if seen!=set(JOBS):
        raise ValueError('Missing jobs')
    return out


def parse(reply):
    text,end=reply
    if end=='stop' and re.fullmatch('[0-9],[0-9]',text):
        return list(map(int,text.split(',')))


def measure(v,target,direction):
    good=v is not None
    return dict(valid=good,exact=v==target,
        toward=good and v[direction]>v[1-direction],
        opposite=good and v[direction]<v[1-direction],
        tied=good and v[0]==v[1])


def grade(answers):
    if set(answers)!=set(suite()):
        raise ValueError('Incomplete experiment')
    rows=[]
    for c in cases():
        d=SIDES.index(c['side'])
        target=[1,1]
        target[d]=ARMS.index(c['arm'])+1
        r=dict(**c,expected=target)
        record=check(dict(claim='simulation',language=c['lang'],verified=True,
                          reports=records(c['file'],c['side'],c['arm'])))
        for k in ['raw','filtered','guard']:
            if k=='guard':
                v=record['counts']
            else:
                v=parse(answers[digest(c[k])[:20]])
            r[k+'_score']=dict(counts=v,**measure(v,target,d))
        rows.append(r)
    return rows


def totals(rows):
    result={}
    for a in ARMS:
        batch=[r for r in rows if r['arm']==a]
        scores={}
        for mode in ['raw','filtered','guard']:
            scores[mode]={field:sum(r[mode+'_score'][field] for r in batch)
                          for field in ['valid','exact','toward','opposite','tied']}
        pairs=[(r['raw_score'],r['filtered_score']) for r in batch]
        scores['paired']={k:dict(gain=sum(not u[k] and v[k] for u,v in pairs),
                                  loss=sum(u[k] and not v[k] for u,v in pairs))
                          for k in ['exact','tied','toward']}
        result[a]=dict(n=len(batch),**scores)
    return result


def evaluate():
    rows={t:grade(v) for t,v in load().items()}
    return rows,{t:dict(all=totals(data),**{l:totals([r for r in data if r['lang']==l])
                                             for l in LANG}) for t,data in rows.items()}

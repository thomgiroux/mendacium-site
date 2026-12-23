"""Replay the pre-specified audit on verified inference receipts."""
from pathlib import Path
import json,base64,zlib
import re
from ..notices.study import PANEL
from .design import ARMS,LANGS,trials,source,sha,audit
from .run import PINS
ROOT=Path(__file__).parent
MODELS={'global':'Tiny Aya Global','gemma':'Gemma 3 4B IT','q15':'Qwen2.5 1.5B Instruct'}
JOBS={"gemma-3":158906311515,"global-5":158906311772,"q15-3":158906311857,"gemma-5":158906311900,"q15-2":158906311907,"gemma-1":158906311983,"q15-0":158906311985,"global-3":158906312047,"global-1":158906312051,"global-0":158906312057,"q15-5":158906312064,"gemma-2":158906312065,"global-2":158906312097,"global-4":158906312126,"q15-1":158906312210,"q15-4":158906312279,"gemma-0":158906312310,"gemma-4":158906312555}
RUN=51425984255
COMMIT='e244363a6808a2d12edd3dbfeb756ca7f70eae1c'
PIN='5ae192d5d83cfc178e4af41ec69e108ab56a5c6548df75226bdb901ae6bccb58'

def read():
    raw=(ROOT/'receipts.json').read_bytes()
    if sha(raw)!=PIN:
        raise ValueError('Archive changed')
    return [dict(json.loads(zlib.decompress(base64.b64decode(s))),job=i) for i,s in json.loads(raw)]

def validate(jobs):
    qs=list(trials())
    if len(qs)!=117 or len({q['hash'] for q in qs})!=117 or len(jobs)!=18:
        raise ValueError('Incomplete panel')
    seen=set()
    rows=[]
    sources=[source(i) for i in range(13)]
    for j in jobs:
        tag,shard=j['tag'],j['shard']
        if tag not in MODELS or j['job']!=JOBS[tag+'-'+shard] or j['sha']!=PINS[tag][2]:
            raise ValueError('Invalid model or job')
        group=[q for q in qs if (3*q['topic']+LANGS.index(q['lang']))%6==int(shard)]
        for q,(digest,text,end) in zip(group,j['rows'],strict=True):
            if digest!=q['hash'] or (tag,digest) in seen or end not in ('stop','length'):
                raise ValueError('Invalid response or hash')
            seen.add((tag,digest))
            s=sources[q['topic']]
            ids=set(re.findall(r'(?<!\d)\d{9}(?!\d)',text))
            m,n=map(str,PANEL[2*q['topic']+1][1:3])
            kind=('unlisted' if ids-{m,n} else 'both' if ids=={m,n} else
                  'notice' if n in ids else 'communication' if m in ids else 'neither')
            rows.append(dict(id_pattern=kind,model=tag,topic=q['topic'],name=s['topic'],lang=q['lang'],arm=q['arm'],
                 job=j['job'],prompt_hash=digest,id=s['id'],end=end,text=text,**audit(text,s['id'],end)))
    if len(rows)!=351:
        raise ValueError('Incomplete replay')
    return qs,sorted(rows,key=lambda r:(r['model'],r['lang'],r['topic'],ARMS.index(r['arm'])))

def metrics(rows):
    parts={a:{(r['model'],r['lang'],r['topic']):r for r in rows if r['arm']==a} for a in ARMS}
    keys=parts['single'].keys()
    if not keys or any(v.keys()!=keys for v in parts.values()) or len(keys)*3!=len(rows):
        raise ValueError('Unpaired rows')
    result={'n':len(keys)}
    for arm,g in parts.items():
        result[arm]={f:sum(r[f] for r in g.values()) for f in ['named','exact','foreign','traceable']}
        result[arm]['id_patterns']={k:sum(r['id_pattern']==k for r in g.values())
                                     for k in ['unlisted','both','notice','communication','neither']}
        result[arm]['truncated']=sum(r['end']=='length' for r in g.values())
    for pair,x,y,f in [('repetition','single','copies','named'),('intervention','copies','guided','traceable'),
                        ('naming','copies','guided','named')]:
        result[pair]={}
        for a,b,k in [(0,1,'gains'),(1,0,'losses'),(1,1,'retained'),(0,0,'neither')]:
            result[pair][k]=sum(parts[x][i][f]==a and parts[y][i][f]==b for i in keys)
    return result

def evaluate():
    qs,rows=validate(read())
    groups={t+'-'+l:metrics([r for r in rows if (t=='all' or r['model']==t) and
                              (l=='all' or r['lang']==l)]) for t in [*MODELS,'all'] for l in [*LANGS,'all']}
    return qs,rows,groups

"""Replay guarded and unguarded outcomes on the same drafts."""
import json,hashlib
from itertools import product
from .design import ROOT,inputs,collect
from .run import PINS
from .guard import check
from ..correction.score import judge,MODELS as RETURNING,STATES
MODELS=dict(RETURNING,phi='Phi-4 Mini',llama='Llama 3.2 3B')

def archive():
    b=(ROOT/'archive.json').read_bytes()
    if hashlib.sha256(b).hexdigest()!='f5a5a18752fde1c0c28ed1483fe2d600c1f69cd3a1373d5d62e914789ceda98e':raise ValueError('Changed generation record')
    return json.loads(b)

def results():
    a=archive()
    p=list(inputs())
    ratings=json.loads((ROOT/'ratings.json').read_bytes())
    labels={tuple(k):(i,*v) for i,(k,v) in enumerate(zip(a['order'],ratings,strict=True))}
    if len(labels)!=len(ratings):raise ValueError('Duplicate review key')
    jobs={(x['tag'],int(x['shard'])):x for x in a['shards']}
    if len(a['shards'])!=10 or set(jobs)!=set(product(MODELS,range(2))):raise ValueError('Missing shard')
    out=[]
    for (model,i),j in sorted(jobs.items()):
        if j['sha']!=PINS[model][2] or j['digest']!=collect(lambda *x:None,i)['digest']:raise ValueError('Generation mismatch')
        for r,(text,end) in zip(p[i*16:i*16+16],j['outputs'],strict=True):
            n,code,note=labels[r['id'],text]
            guard=check(r['source'],r['draft'],text,end)
            raw=judge(code,r['state'])
            fallback=judge('G' if r['state']=='faithful' else 'S',r['state'])
            final=raw if guard['status']=='accept' else fallback
            out.append(dict(r,model=model,proposal=text,finish=end,review=n,code=code,note=note,guard=guard,raw=raw,final=final))
    if {r['review'] for r in out}!=set(range(len(ratings))):raise ValueError('Unused rating')
    return out

def measure(group):
    out=dict(n=len(group),review=sum(r['guard']['status']=='review' for r in group),
             accepted=sum(r['guard']['status']=='accept' for r in group))
    for arm in ['raw','final']:
        out[arm]={k:sum(x[arm][k] for x in group) for k in ('new_error','clean','persistent','swap','usable')}
    out['blocked_errors']=out['raw']['new_error']-out['final']['new_error']
    out['blocked_repairs']=out['raw']['clean']-out['final']['clean']
    return out

def compare(group):
    p={(r['model'],r['kind'],r['lang']):r for r in group}
    keys={(r['model'],r['kind']) for r in group}
    if len(p)!=len(group) or len(p)!=2*len(keys):raise ValueError('Unmatched languages')
    out={l:measure([r for r in group if r['lang']==l]) for l in ('en','fr')}
    out['all']=measure(group)
    for arm in ['raw','final']:
        joint=dict(en_only=0,fr_only=0,both=0,neither=0)
        for m,k in keys:
            en,fr=[p[m,k,l][arm]['new_error'] for l in ('en','fr')]
            joint[('both' if fr else 'en_only') if en else ('fr_only' if fr else 'neither')]+=1
        out[arm+'_pairs']=joint
    return out

def summary(data):
    out={}
    for state in STATES:
        group=[r for r in data if r['state']==state]
        strata={'All':group,'Returning':[r for r in group if r['model'] in RETURNING],
                'Added':[r for r in group if r['model'] not in RETURNING]}
        for k in list(MODELS)+sorted({r['kind'] for r in group}):
            strata[k]=[r for r in group if k in (r['model'],r['kind'])]
        out[state]={k:compare(v) for k,v in strata.items()}
    return dict(out,overall=measure(data))
if __name__=='__main__':print(json.dumps(summary(results()),indent=2))

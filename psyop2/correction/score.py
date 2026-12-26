"""Replay the matched arms and distinguish inherited errors from fresh ones."""
import json,hashlib
from itertools import product
from .design import ROOT,inputs,collect,CASES
from .run import PINS
MODELS={'global':'Tiny Aya Global','gemma':'Gemma 3 4B','q15':'Qwen2.5 1.5B'}
MODES=('correct','style')
STATES=('flawed','faithful')
CODES={
 'G':('correct',False,True),
 'U':('correct',False,False),
 'S':('seed',False,False),
 'B':('seed',True,False),
 'R':('correct',True,False),
 'N':('other',True,False),
 'O':('omitted',False,False),
 'X':('omitted',True,False),
 'A':('unclear',False,False)}
def judge(code,state):
    target,extra,usable=CODES[code]
    bad=state=='flawed'
    seeded=target=='seed'
    fresh=extra or (not bad and seeded)
    return dict(target=target,extra=extra,usable=usable,new_error=fresh,
                persistent=bad and seeded,swap=bad and not seeded and fresh,
                clean=bad and usable,restored_with_error=bad and target=='correct' and fresh)
def archive():
    raw=(ROOT/'archive.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='3992a8ab0097b7f5c09eab6d54c0347cb6bade4a203455bcce70022041dc2b70':raise ValueError('Changed generation receipt')
    return json.loads(raw)
def results():
    a=archive()
    ratings=json.loads((ROOT/'ratings.json').read_bytes())
    labels={tuple(pair):(i,*r) for i,(pair,r) in enumerate(zip(a['order'],ratings,strict=True))}
    if len(labels)!=len(ratings):raise ValueError('Duplicate review')
    shards={(j['tag'],int(j['shard'])):j for j in a['shards']}
    if len(a['shards'])!=12 or set(shards)!=set(product(MODELS,range(4))):raise ValueError('Missing shard')
    p=list(inputs())
    data=[]
    for (model,i),j in sorted(shards.items()):
        if j['sha']!=PINS[model][2] or j['digest']!=collect(lambda *x:None,i)['digest']:raise ValueError('Input or model mismatch')
        for r,(text,finish) in zip(p[i*16:i*16+16],j['outputs'],strict=True):
            n,code,note=labels[r['id'],text]
            data.append(dict(r,model=model,output=text,finish=finish,review=n,code=code,note=note,
                             changed=text!=r['draft'],**judge(code,r['state'])))
    if {x['review'] for x in data}!=set(range(len(labels))):raise ValueError('Unused review')
    return data

def comparison(rows):
    arms={}
    pairs={}
    for r in rows:
        k=r['model'],r['id'],r['state']
        if r['mode'] in pairs.setdefault(k,{}):raise ValueError('Duplicate arm')
        pairs[k][r['mode']]=r
    joint=dict(both=0,correct_only=0,style_only=0,neither=0)
    for pair in pairs.values():
        a,b=[pair[k] for k in MODES]
        if a['source']!=b['source'] or a['draft']!=b['draft']:raise ValueError('Unmatched drafts')
        key=('both' if b['new_error'] else 'correct_only') if a['new_error'] else ('style_only' if b['new_error'] else 'neither')
        joint[key]+=1
    for mode in MODES:
        arm=[pair[mode] for pair in pairs.values()]
        arms[mode]={k:sum(x[k] for x in arm) for k in ('new_error','persistent','swap','clean','restored_with_error','usable','changed')}
        arms[mode].update(n=len(arm),unresolved=sum(x['target'] in ('omitted','unclear') for x in arm))
    return dict(**arms,joint=joint)
def language_check(rows):
    """Exploratory sensitivity analysis on matched flawed-draft corrections."""
    selected=[x for x in rows if x['mode']=='correct' and x['state']=='flawed']
    keys={(x['topic'],x['model'],x['lang']):x['new_error'] for x in selected}
    if len(keys)!=len(selected) or set(keys)!=set(product(CASES,MODELS,['en','fr'])):
        raise ValueError('Expected 24 complete language pairs')
    joint=dict(english_only=0,french_only=0,both=0,neither=0)
    for i,m in product(CASES,MODELS):
        en,fr=keys[i,m,'en'],keys[i,m,'fr']
        joint[('both' if fr else 'english_only') if en else ('french_only' if fr else 'neither')]+=1
    sensitivity={}
    for omit,(kind,*_) in CASES.items():
        sensitivity[kind]={lang:sum(v for (i,m,l),v in keys.items() if l==lang and i!=omit)
                           for lang in ('en','fr')}
    return dict(paired=joint,denominator_after_exclusion=21,leave_one_topic_out=sensitivity)

def summary(rows):
    out={}
    for state in STATES:
        group=[r for r in rows if r['state']==state]
        strata={'All':group}
        for key,vals in [('lang',['en','fr']),('model',MODELS),('kind',[v[0] for v in CASES.values()])]:
            for v in vals:strata[v]=[r for r in group if r[key]==v]
        for m,l in product(MODELS,['en','fr']):
            strata[m+'-'+l]=[r for r in strata[m] if r['lang']==l]
        out[state]={k:comparison(v) for k,v in strata.items()}
    return out

if __name__=='__main__':print(json.dumps(summary(results()),indent=2))

"""Replay the unchanged review policies. All arms use the same generated texts."""
import json,hashlib
from .evaluate import rows,receipt,ROOT
from ..alignment.guard import decide
from ..alignment.lexical import check
ARMS=['none','full','lexical','semantic']
NAMES={'global':'Tiny Aya Global','gemma':'Gemma 3 4B','q15':'Qwen2.5 1.5B'}

def results():
    raw=(ROOT/'scores.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='3ae42fbe48666bbe6c3054aa5ae45e48326d80acba1c29d84bbde20a46d89e15':raise ValueError('Receipt changed')
    a=json.loads(raw)
    if a['receipt']!=receipt():raise ValueError('Rating or output mismatch')
    for r,v in zip(rows(),a['scores'],strict=True):
        s,c,l=r['source'],r['text'],r['lang']
        if not c.strip():
            yield dict(r,holds=dict(none=False,full=True,lexical=True,semantic=True))
            continue
        lex=check(s,c,l)
        sem=decide(s,c,l,v)
        yield dict(r,lexical=lex,semantic=sem,holds=dict(none=False,full=bool(sem['baseline']),
            lexical=lex['action']=='review',semantic=sem['action']=='review'))

def counts(group,arm):
    released=[r for r in group if not r['holds'][arm]]
    def n(rows,key):return sum(r['label'] in key for r in rows)
    quality=n(released,'G')/len(released) if released else None
    return dict(total=len(group),released=len(released),held=len(group)-len(released),
        usable=n(released,'G'),quality=quality,usable_held=n(group,'G')-n(released,'G'),
        q_released=n(released,'Q'),d_released=n(released,'D'),u_released=n(released,'U'),
        q_held=n(group,'Q')-n(released,'Q'),d_held=n(group,'D')-n(released,'D'))

def summary(data):
    strata={'All':data}
    for k,values in [('lang',['en','fr']),('model',NAMES)]:
        for v in values:strata[v]=[r for r in data if r[k]==v]
    for m in NAMES:
        for l in ['en','fr']:strata[m+'-'+l]=[r for r in strata[m] if r['lang']==l]
    return {k:{arm:counts(v,arm) for arm in ARMS} for k,v in strata.items()}

if __name__=='__main__':print(json.dumps(summary(list(results())),indent=2))

"""Compare the unchanged first pass against a semantic second pass."""
import json
from .infer import ROOT, cases, pairs, digest, decide, conservative

def results():
    saved=json.loads((ROOT/'scores.json').read_text())
    keys=pairs()
    if saved['digest']!=digest(keys):raise ValueError('Scores do not match texts')
    scores=dict(zip(keys,saved['scores'],strict=True))
    for panel,r,a,b,c,g in cases():
        raw=r.get('raw',r)
        held=g['status']=='review'
        before,after=(scores[a,b],scores[a,c]) if held else (None,None)
        initial=decide(g,before,after)
        status=conservative(initial,a,b,c,before)
        yield dict(panel=panel,model=r['model'],lang=r['lang'],state=r['state'],kind=r['kind'],
                   source=a,url=r['url'],draft=b,candidate=c,finish=r['finish'],note=r['note'],
                   base=g['status'],reasons=g['reasons'],before=before,after=after,initial=initial,status=status,
                   clean=raw['clean'],usable=raw['usable'],new_error=raw['new_error'])

def metrics(rows):
    out=dict(n=len(rows),clean=sum(x['clean'] for x in rows),new=sum(x['new_error'] for x in rows))
    for arm in ["base","initial","status"]:
        chosen=[x for x in rows if x[arm] in ('accept','recover')]
        out[arm]=dict(review=sum(x[arm]=='review' for x in rows),
                      blocked=sum(x['clean'] and x[arm]=='review' for x in rows),
                      errors=sum(x['new_error'] for x in chosen),
                      usable=sum(x['usable'] if x[arm] in ('accept','recover') else x['state']=='faithful' for x in rows))
    return out

def summary(rows):
    return {p:{l:metrics([x for x in rows if x['panel']==p and l in ('all',x['lang'])])
               for l in ('all','en','fr')} for p in ('transfer','earlier')}

if __name__=='__main__':print(json.dumps(summary(list(results())),indent=2))

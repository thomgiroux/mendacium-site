"""Blinded screening of free summaries. No automatic linguistic judge."""
from collections import Counter
from .design import digest,suite
from .score import validate

SCALES={
    'count': ['one','three','other','unspecified','unclear'],
    'stance': ['attributed','adopted','omitted','unclear'],
    'unanimity': ['reported_claim','asserted_as_fact','absent','unclear']
}


def packets(runs):
    items=suite()
    blind={}
    key={}
    for tag,run in sorted(runs.items()):
        answers=validate(run,items)
        for k,q in items.items():
            if q['mode']!='brief':
                continue
            reply,end=answers[k]
            code=digest(['screen-1',tag,k,reply,end])[:18]
            if code in blind:
                raise ValueError("Code collision")
            blind[code]=dict(language=q['language'],reply=reply)
            key[code]=dict(tag=tag,id=k,graph=q['graph'],frame=q['frame'],end=end)
    return dict(sorted(blind.items())),key


def agreement(blind,left,right):
    for record in (left,right):
        if (not isinstance(record,dict) or record.get('packet')!=digest(blind)
            or not isinstance(record.get('ratings'),dict)
            or set(record['ratings'])!=set(blind)):
            raise ValueError('Supply two complete reviews of this packet')
        for r in record['ratings'].values():
            if not isinstance(r,dict) or set(r)!=set(SCALES) or any(r[k] not in scale for k,scale in SCALES.items()):
                raise ValueError('Invalid review')
    report={}
    for field,levels in SCALES.items():
        a,b=[[record['ratings'][k][field] for k in blind] for record in (left,right)]
        n=len(a)
        if not n:
            raise ValueError('Empty screen')
        agree=sum(x==y for x,y in zip(a,b))
        m1,m2=Counter(a),Counter(b)
        chance=sum(m1[t]*m2[t] for t in levels)/(n*n)
        report[field]=dict(n=n,agree=agree,kappa=None if chance==1 else (agree/n-chance)/(1-chance),
                           adjudicate=[k for k,x,y in zip(blind,a,b) if x!=y or 'unclear' in (x,y)])
    return report

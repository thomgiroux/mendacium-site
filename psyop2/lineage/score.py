from itertools import groupby
from .design import digest,NOTES
from .archive import ROOT,load,pairs,read_json
from .detect import lexical,features

METRICS=('lexical','semantic','hybrid')


def trials(archive,info):
    texts=[r['text'] for r in archive.values()]
    if info['suite']!=digest(texts):
        raise ValueError('Encoder input mismatch')
    # IDF is transductive within each split. No test reports affect calibration.
    vectors={}
    for dev in (True,False):
        keys=[k for k in archive if (k[1]<4)==dev]
        vectors.update(zip(keys,lexical([archive[k]['text'] for k in keys])))
    for (x,y),score in zip(pairs(),info['scores'],strict=True):
        if not -1.00001<=score<=1.00001:
            raise ValueError('Invalid cosine')
        _,i,l,a=x
        _,_,r,b=y
        f=features(archive[x]['text'],archive[y]['text'],vectors[x],vectors[y],score)
        yield dict(topic=i,left=l,right=r,a=a,b=b,exact=a==b,
                   equivalent={a,b}=={'A','D'},numbers=any(c.isdigit() for c in NOTES[i][1]),
                   **f)


def flags(rows,m,t):
    tp=sum(q['exact'] and q[m]>=t for q in rows)
    fp=sum(not q['exact'] and q[m]>=t for q in rows)
    n=sum(q['exact'] for q in rows)
    alt=[q for q in rows if q['equivalent']]
    return dict(tp=tp,fp=fp,positives=n,negatives=len(rows)-n,
                alt=sum(q[m]>=t for q in alt),alt_n=len(alt),
                precision=tp/(tp+fp) if tp+fp else None,recall=tp/n)


def calibration(dev,m):
    if not dev or any(v['topic']>=4 for v in dev):
        raise ValueError('Only development rows')
    best=None
    for t in {q[m] for q in dev}|{2.0}:
        r=flags(dev,m,t)
        if r['fp']*10<=r['negatives']:
            best=max(best or (-1,0,0),(r['tp'],-r['fp'],t))
    return best[2]


def summary(rows,m,t):
    ranks=[]
    for _,pack in groupby(rows,lambda v:(v['topic'],v['left'],v['right'],v['a'])):
        group=list(pack)
        if {q['b'] for q in group}!=set('ABCD') or len(group)!=4:
            raise ValueError('Incomplete candidate group')
        top=max(q[m] for q in group)
        winners=[q for q in group if q[m]==top]
        ranks.append([sum(q['exact'] for q in winners)/len(winners),
                      sum(q['exact'] or q['equivalent'] for q in winners)/len(winners)])
    return dict(n=len(ranks),top1=sum(v[0] for v in ranks)/len(ranks),
                relaxed=sum(v[1] for v in ranks)/len(ranks),**flags(rows,m,t))


def evaluate():
    a=load()
    info=read_json((ROOT/'scores.json').read_bytes())
    data=list(trials(a,info))
    dev=[v for v in data if v['topic']<4]
    test=[v for v in data if v['topic']>=4]
    out={}
    for m in METRICS:
        t=calibration(dev,m)
        slices=dict(all=test,dev=dev)
        for k,f in [('same',lambda v:v['left']==v['right']),('cross',lambda v:v['left']!=v['right']),
                    ('numbers',lambda v:v['numbers']),('words',lambda v:not v['numbers'])]:
            slices[k]=[v for v in test if f(v)]
        out[m]=dict(threshold=t,**{k:summary(g,m,t) for k,g in slices.items()})
    return a,data,out

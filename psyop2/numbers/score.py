from .run import ROOT,items,digest,json
from .guard import check
NAMES={'deberta':'mDeBERTa','mini':'MiniLM','xlmr':'XLM-R large'}
def load():
    data=json.loads((ROOT/'scores.json').read_text())
    pins=json.loads((ROOT/'pins.json').read_text())
    expected=digest()
    if set(data)!=set(pins):raise ValueError('Incomplete model set')
    for k,v in data.items():
        if v['digest']!=expected or any(v[a]!=b for a,b in pins[k].items()) or v['tag']!=k:raise ValueError(k)
        if not all(0<=p<=1 for p in v['scores']):raise ValueError('Invalid score')
    return data

def rows():
    for k,v in load().items():
        points=list(zip(items(),v['scores'],strict=True))
        for i in range(0,len(points),4):
            batch=points[i:i+4]
            cache={(x['source'],x['claim']):p for x,p in batch}
            for x,p in batch:
                g=check(x['source'],x['claim'],lambda s,c:cache[s,c])
                yield dict(x,model=k,score=p,guard=g)

def stats(r):
    def arm(a):return [x for x in r if x['arm']==a]
    def high(a):return sum(x['score']>=.95 for x in arm(a))
    def passed(a):return sum(x['guard']['status']=='pass' for x in arm(a))
    pairs=[(x['score'],y['score']) for x,y in zip(arm('swap'),arm('removed'),strict=True)]
    return dict(n=len(pairs),correct=high('correct'),swap=high('swap'),removed=high('removed'),foil=high('foil'),
                up=sum(a>=.95>b for a,b in pairs),down=sum(b>=.95>a for a,b in pairs),
                mean=round(sum(a-b for a,b in pairs)/len(pairs),5),
                kept=passed('correct'),errors=passed('swap'))
def summary(r):
    return {m:{l:stats([x for x in r if x['model']==m and l in ('all',x['lang'])]) for l in ('all','en','fr')} for m in NAMES}
if __name__=='__main__':print(json.dumps(summary(list(rows())),indent=2))

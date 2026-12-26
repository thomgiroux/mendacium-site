"""Matched comparisons. Counts always refer to topics within a model."""
from .run import MODELS,digest,items,ROOT,json
from itertools import product
LANG=('en','fr')
NAMES={'deberta':'mDeBERTa','mini':'MiniLM','xlmr':'XLM-R large'}
def load():
    data=json.loads((ROOT/'scores.json').read_text())
    expected=digest()
    if len(data)<2:raise ValueError('Need competing models')
    for k,v in data.items():
        if v['digest']!=expected or v['repo']!=MODELS[k] or v['tag']!=k:raise ValueError(k)
        if not all(0<=p<=1 for p in v['scores']):raise ValueError('Invalid scores')
    return data
def rows():
    for k,v in load().items():
        for x,p in zip(items(),v['scores'],strict=True):
            yield dict(x,model=k,score=p)
def compare(group,t=.95):
    by={}
    for x in group:
        y=by.setdefault(x['topic'],{})
        if x['kind'] in y:raise ValueError('Duplicate')
        y[x['kind']]=x['score']
    a=list(by.values())
    def count(k):return sum(x[k]>=t for x in a)
    return dict(n=len(a),**{k:count(k) for k in ('base','good','bad','supported','mixed','reverse')},
                up=sum(x['bad']<t<=x['mixed'] for x in a),
                down=sum(x['mixed']<t<=x['bad'] for x in a),
                mean_change=round(sum(x['mixed']-x['bad'] for x in a)/len(a),5),
                both_high=sum(min(x['base'],x['bad'])>=t for x in a),
                caught_by_split=sum(x['mixed']>=t and x['bad']<t for x in a),
                true_split=sum(min(x['base'],x['good'])>=t for x in a),
                true_lost=sum(x['supported']>=t and min(x['base'],x['good'])<t for x in a))
def summary(r,t=.95):
    return {m:{a+'-'+b:compare([x for x in r if (x['model'],x['evidence'],x['language'])==(m,a,b)],t)
               for a,b in product(LANG,repeat=2)} for m in sorted({x['model'] for x in r})}
if __name__=='__main__':print(json.dumps(summary(list(rows())),indent=2))

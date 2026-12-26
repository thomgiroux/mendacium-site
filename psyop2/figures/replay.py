from .bind import ROOT,index,verify,compare,json,hashlib
from ..numbers.score import rows,NAMES

def inputs():
    ledger=json.loads((ROOT/'ledger.json').read_text())
    base=json.loads((ROOT.parent/'numbers/panel.json').read_text())
    for r,x in zip(base,ledger,strict=True):
        if hashlib.sha256(r['source'].encode()).hexdigest()!=x['source_hash']:raise ValueError('Source mismatch')
        yield r,x['annotations']

def replay():
    old=list(rows())
    for r,annotations in inputs():
        for n,fact in enumerate(index(r['source'],annotations)):
            for arm in ['correct','swap','foil']:
                a=[x for x in old if (x['topic'],x['lang'],x['target'],x['arm'])==(r['topic'],r['lang'],n,arm)]
                if len(a)!=3 or {x['source'] for x in a}!={r['source']} or len({x['claim'] for x in a})!=1:raise ValueError('Pair mismatch')
                claim=a[0]['claim']
                result=verify(r['source'],claim,annotations)
                yield dict(topic=r['topic'],lang=r['lang'],url=r['url'],source=r['source'],annotations=annotations,
                           claim=claim,arm=arm,field_check=result,
                           prior={x['model']:x['guard']['status'] for x in a})

def summary(data):
    out={}
    for arm in ['correct','swap','foil']:
        group=[x for x in data if x['arm']==arm]
        ok=[x for x in group if x['field_check']['status']=='match']
        out[arm]=dict(total=len(group),matched=len(ok),previous=sum(list(x['prior'].values()).count('pass') for x in group),
                      recovered=sum(list(x['prior'].values()).count('review') for x in ok),
                      lost=sum(list(x['prior'].values()).count('pass') for x in group if x not in ok))
    return out

if __name__=='__main__':print(json.dumps(summary(list(replay())),indent=2))

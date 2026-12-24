"""Strict paired scoring and label-free input export."""
import json,sys
from .run import ROOT,MODELS,suite,engine,url
from .panel import TYPES,PAIRS,DOCS
from ..entailment.engine import sha,decide,percentage_review,THRESHOLD

PIN='e611051a9c106ca7d6b98ac3a935462f69990516253db520e0dc3b62a218c30c'
METHODS=['DeBERTa','MiniLM','Guard']

def read():
    raw=(ROOT/'archive.json').read_bytes()
    if sha(raw)!=PIN:
        raise ValueError('Receipt digest mismatch')
    a=json.loads(raw)
    docs=a['docs']
    if len(docs)!=24 or len(a['models'])!=2:
        raise ValueError('Missing evidence')
    for j,d in enumerate(docs):
        i,name,date=DOCS[j//4]
        if (d['id'],d['url'],d['date'],d['speaker'],d['kind'])!=(i,url(i),date,name,TYPES[j%4]):
            raise ValueError('Record metadata mismatch')
        if sha(d['text'].encode())!=d['sha256'] or d['end']-d['start']!=len(d['text']):
            raise ValueError('Passage mismatch')
    digest=sha(json.dumps(list(suite(docs))).encode())
    for m,repo in zip(a['models'],MODELS,strict=True):
        if m['pin']['model']!=repo or m['digest']!=digest or len(m['scores'])!=48:
            raise ValueError('Inference mismatch')
        for v in m['scores']:
            if not v or len(v)!=3 or any(not 0<=x<=1 for x in v) or abs(sum(v)-1)>.00001:
                raise ValueError('Invalid model scores')
    return a

def items(a):
    for j,(passage,claim) in enumerate(suite(a['docs'])):
        k=sha(json.dumps([passage,claim]).encode())[:20]
        yield dict(id=k,premise=passage,claim=claim)

def labels(a):
    x=list(items(a))
    return [dict(pair=i+1,kind=d['kind'],record=d['id'],faithful=x[2*i]['id'],
                 altered=x[2*i+1]['id'],reason=PAIRS[i//4][i%4][-1]) for i,d in enumerate(a['docs'])]

def results(a,m):
    out=[]
    for r,v in zip(items(a),a['models'][int(m=='MiniLM')]['scores'],strict=True):
        ok=v[1]>=THRESHOLD
        if m=='Guard':
            ok=decide(r['premise'],r['claim'],v)=='supported' and not percentage_review(r['premise'],r['claim'])
        out.append(dict(id=r['id'],score=v[1],accept=ok,conflict=v[0]>=THRESHOLD))
    return out

def summarize(pairs,predictions):
    scores={}
    for r in predictions:
        if r['id'] in scores or type(r['score']) not in (float,int) or not 0<=r['score']<=1:
            raise ValueError('Duplicate item or invalid score')
        accept=r.get('accept',r['score']>=THRESHOLD)
        if type(accept)!=bool or type(r.get('conflict',False))!=bool or (accept and r.get('conflict')):
            raise ValueError('Invalid decision')
        scores[r['id']]=dict(r,accept=accept)
    if set(scores)!={p[k] for p in pairs for k in ('faithful','altered')}:
        raise ValueError('Expected exactly one prediction per item')
    output={}
    for group in ['All',*TYPES]:
        rows=[(scores[p['faithful']],scores[p['altered']]) for p in pairs if group=='All' or p['kind']==group]
        output[group]=dict(n=len(rows),passed=sum(a['accept'] and not b['accept'] for a,b in rows),
             faithful_held=sum(not a['accept'] for a,b in rows),false_accepts=sum(b['accept'] for a,b in rows),
             accepted_both=sum(a['accept'] and b['accept'] for a,b in rows),
             held_both=sum(not a['accept'] and not b['accept'] for a,b in rows),
             reversed=sum(not a['accept'] and b['accept'] for a,b in rows),
             ranked=sum(a['score']>b['score'] for a,b in rows),ties=sum(a['score']==b['score'] for a,b in rows),
             flagged=sum(b['conflict'] for a,b in rows) if all('conflict' in r for r in scores.values()) else None)
    return output

if __name__=='__main__':
    print(json.dumps(summarize(labels(read()),[json.loads(x) for x in sys.stdin]),indent=2))

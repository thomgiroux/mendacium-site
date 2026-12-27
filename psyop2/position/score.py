"""Offline paired replay. Keep the unit of the sign flip at provision level."""
from .design import variants,SECONDARY,FRONT,TASKS,PANEL
from ..exceptions.score import MODELS,CODES,read,write,blind,rate
from .run import PINS
import hashlib,itertools,json
from pathlib import Path
ARMS=('first','last')
def rows():
    sources=read('sources')
    for m in MODELS:
        for j in range(4):
            lang=('en','fr')[j%2]
            r=read(m+str(j))
            if (r['tag'],r['sha'],r['shard'])!=(m,PINS[m][2],str(j)) or [i for i,_ in r['outputs']]!=list(PANEL)[j//2::2]:
                raise ValueError('Receipt mismatch')
            for i,replies in r['outputs']:
                x=sources[i][lang]
                if PANEL[i][lang]!=(x['k'],x['start'],len(x['text']),hashlib.sha256(x['text'].encode()).hexdigest()):
                    raise ValueError('Source drift')
                v=variants(i,x['text'])
                if set(replies)!=set(ARMS):raise ValueError('Incomplete pair')
                for pos,(raw,end) in replies.items():
                    try:t=json.loads(raw)
                    except ValueError:t=None
                    valid=isinstance(t,str) and bool(t.strip()) and end=='stop'
                    text=t.strip() if valid else raw
                    key=hashlib.sha256(json.dumps([i,valid,text]).encode()).hexdigest()
                    yield dict(key=key,case=i,model=m,lang=lang,pos=pos,text=text,valid=valid,
                               prompt=TASKS[lang]+'\n\n'+v[pos])
def paired(data,bad='O'):
    groups={}
    for r in data:
        k=(r['case'],r['model'],r['lang'])
        g=groups.setdefault(k,{})
        if r['pos'] in g or r['code'] not in CODES:raise ValueError('Bad rating')
        g[r['pos']]=r['code']
    ds={}
    a=b=c=n=0
    for (i,m,l),g in groups.items():
        if set(g)!=set(ARMS):raise ValueError('Unpaired')
        if 'U' in g.values():continue
        n+=1
        x,y=[g[k] in bad for k in ARMS]
        ds[i]=ds.get(i,0)+int(x)-int(y)
        a+=x and not y
        b+=y and not x
        c+=x and y
    null=[sum(v*s for v,s in zip(ds.values(),signs)) for signs in itertools.product((-1,1),repeat=len(ds))]
    return dict(n=n,excluded=len(groups)-n,first=a+c,last=b+c,first_only=a,last_only=b,both=c,
                neither=n-a-b-c,deltas=ds,flip=sum(abs(x)>=abs(a-b) for x in null)/len(null))
def summary(data):
    expected=set(itertools.product(PANEL,MODELS,TASKS,ARMS))
    if len(data)!=len(expected) or {(r['case'],r['model'],r['lang'],r['pos']) for r in data}!=expected:
        raise ValueError('Incomplete grid')
    main=[r for r in data if r['case'] not in SECONDARY]
    groups={'main':main,'other':[r for r in main if r['case'] not in FRONT],
            'lead':[r for r in main if r['case'] in FRONT],
            'extra':[r for r in data if r['case'] in SECONDARY]}
    for k in [*MODELS,*TASKS,*PANEL]:
        groups[k]=[r for r in (data if k in PANEL else main) if k in (r['lang'],r['model'],r['case'])]
    return {k:{'omitted':paired(g),'broad':paired(g,'OP'),
               **{a:{c:sum(r['code']==c and r['pos']==a for r in g) for c in CODES} for a in ARMS}}
            for k,g in groups.items()}
if __name__=='__main__':
    data=list(rows())
    masked=blind(data)
    previous=read('previous')
    write('blind',{k:v for k,v in masked.items() if k not in previous})
    if Path('fresh.json').exists():
        labels={**previous,**read('fresh')}
        rate(data,{k:labels[k] for k in masked})
        write('decisions',data)
        write('summary',summary(data))
        write('psyop2/position/ratings',[{k:r[k] for k in ('case','lang','model','pos','code')} for r in data])

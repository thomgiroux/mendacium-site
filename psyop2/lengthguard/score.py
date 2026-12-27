import json
from pathlib import Path
from .keys import key,has
from .design import CAPS,prompts
from .guard import protect,decode,records
from ..crosstopic.score import MODELS,PINS
def read(name):return json.loads(Path(name+'.json').read_text())
p=read('sources')
def assess(i,v):
    text=decode(v)
    raw=text if text else v[0]
    number=p[i]['value'] in [x['value'] for x in records(raw)]
    cue=has(i,raw)
    return dict(complete=bool(text),cut=v[1]=='length',number=number,cue=cue,
                match=bool(text and number and cue),lost=bool(text and number and not cue),
                fragment=bool(not text and number and not cue),raw=raw)
def rows():
    seen=set()
    for m in MODELS:
        for j in range(4):
            r=read(m+str(j))
            assert (r['tag'],r['sha'],r['shard'])==(m,PINS[m][2],str(j))
            for i,h,v in r['outputs']:
                assert (i,m) not in seen and p[i]['source_hash']==h and set(v)=={'24','48','128'}
                seen.add((i,m))
                a={c:assess(i,v[str(c)]) for c in CAPS}
                for c in CAPS[:-1]:
                    a[c]['prefix']=v['128'][0].startswith(v[str(c)][0])
                    a[c]['changed']=a[c]['complete'] and v[str(c)]!=v['128']
                    a[c]['rescued']=a[c]['cut'] and a[128]['match']
                    a[c]['recoveredCue']=a[c]['fragment'] and a[128]['match'] and a[c]['prefix']
                    a[c]['retryMatch']=a[c]['match'] or a[c]['rescued']
                    a[c]['guard']=protect(p[i],v[str(c)],retry=lambda:v['128'])
                group='stress' if i.startswith('stress') else 'excluded' if i=='13_684en/0' else 'speech'
                yield dict(id=i,model=m,group=group,lang=i.split('/')[0][-2:],kind=key(i)[0],a=a)
    assert seen=={(i,m) for i in p for m in MODELS}
def stats(rs,c):
    a=[r['a'][c] for r in rs]
    out=dict(n=len(a))
    for k in a[0]:
        if type(a[0][k])==bool:out[k]=sum(x[k] for x in a)
    if c!=128:
        for k in ['verbatim','retry','source','review']:
            out[k]=sum(x['guard']['status']==k for x in a)
    return out
def summary(data):
    return {g:{k:{c:stats([r for r in data if r['group']==g and k in ('all',r['model'],r['lang'],r['kind'])],c) for c in CAPS}
               for k in ['all',*MODELS,'en','fr',*sorted({r['kind'] for r in data if r['group']==g})]} for g in ['speech','stress']}
if __name__=='__main__':
    data=list(rows())
    for name,value in [('decisions',data),('summary',summary(data)),('prompts',{i:prompts(x,'claim')['transit'] for i,x in p.items()})]:
        Path(name+'.json').write_text(json.dumps(value,indent=2,ensure_ascii=False))
    for g,v in summary(data).items():print(g,v['all'])

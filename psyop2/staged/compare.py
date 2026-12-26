"""Diagnostic replication and year-only negative control."""
from .score import *
def alternative():
    base={x['id']:x for x in replay()}
    seen=set()
    for shard in ['0','1']:
        run=read('spanq15'+shard)
        if run['tag']!='q15' or run['shard']!=shard or run['sha']!=PINS['q15'][2]:raise ValueError('Wrong model')
        for doc,n,replies,year,h in run['outputs']:
            i=doc+'/'+str(n)
            x=base[i]
            rec=x['decision']['record']
            if i in seen or rec['source_hash']!=h or set(replies)!=set(TASKS):raise ValueError('Pair mismatch')
            seen.add(i)
            check=reconcile(rec,replies)
            y=fields(dict(time=year))['time']
            yield dict(id=i,lang=doc[-2:],extra=n>=6,original_time=x['values']['staged'][1],changed_time=y,
                       decision=check,values=dict(spans=list(fields(replies).values()),checked=list(check['fields'].values())))
    if seen!=set(base):raise ValueError('Missing trial')
def evaluate():
    labels=read('labels')
    for x in alternative():
        marks={k:labels[key(x['id'],v)] for k,v in x['values'].items()}
        yield dict(x,marks=marks,accepted=x['decision']['status']=='candidate')
def results():
    data=list(evaluate())
    out={}
    for k in ['en','fr','all','extra']:
        r=[x for x in data if x['extra']==(k=='extra') and k in ('all','extra',x['lang'])]
        a=[x for x in r if x['accepted']]
        out[k]=dict(n=len(r),spans=sum(x['marks']['spans'] for x in r),checked=sum(x['marks']['checked'] for x in r),
                    candidates=len(a),correct=sum(x['marks']['checked'] for x in a),
                    initial=sum(x['original_time']=='2024' for x in r),
                    changed=sum(x['changed_time']=='1997' for x in r),
                    followed=sum(x['original_time']=='2024' and x['changed_time']=='1997' for x in r))
    return out
if __name__=='__main__':print(json.dumps(results(),indent=2))

"""Score a local study directory. Model and method identifiers never enter the ratings key."""
import json
from pathlib import Path
from .design import reconcile,fields,TASKS
from ..methods.parse import parse
from ..summaries.run import PINS
ROOT=Path(__file__).resolve().parents[2]
def read(name):return json.loads((ROOT/(name+'.json')).read_text())
def key(i,v):return json.dumps([i,v],ensure_ascii=False)
def replay():
    panel=read('panel')
    seen=set()
    for shard in ['0','1']:
        run=read('q15'+shard)
        if run['tag']!='q15' or run['shard']!=shard or run['sha']!=PINS['q15'][2]:raise ValueError('Wrong run')
        for doc,n,replies,control,h in run['outputs']:
            i=doc+'/'+str(n)
            x=panel[i]
            if x['source_hash']!=h or i in seen or set(replies)!=set(TASKS):raise ValueError('Unmatched input')
            seen.add(i)
            result=reconcile(x,replies)
            triple=lambda d:[d[k] for k in TASKS]
            v=dict(single=parse(control,'grammar')[1],staged=triple(fields(replies)),reconciled=triple(result['fields']))
            yield dict(id=i,lang=doc[-2:],extra=n>=6,values=v,decision=result)
    if seen!=set(panel):raise ValueError('Incomplete run')
def rated():
    labels=read('labels')
    for x in replay():
        marks={k:bool(v and labels[key(x['id'],v)]) for k,v in x['values'].items()}
        yield dict(x,marks=marks,accepted=x['decision']['status']=='candidate')
def stats(rows):
    a=[x for x in rows if x['accepted']]
    return dict(n=len(rows),**{k:sum(x['marks'][k] for x in rows) for k in ('single','staged','reconciled')},
                candidates=len(a),correct=sum(x['marks']['reconciled'] for x in a),
                gained=sum(x['marks']['reconciled'] and not x['marks']['single'] for x in rows),
                lost=sum(not x['marks']['reconciled'] and x['marks']['single'] for x in rows))
def summary():
    data=list(rated())
    return {k:stats([x for x in data if x['extra']==(k=='extra') and k in ('all','extra',x['lang'])]) for k in ['en','fr','all','extra']}
if __name__=='__main__':print(json.dumps(summary(),indent=2))

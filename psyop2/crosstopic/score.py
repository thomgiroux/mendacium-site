"""Compare all three answers to the same target, including malformed attempts."""
import json
from pathlib import Path
from .design import ARMS,TASKS,EXAMPLES,prompts,signals,records
from ..yearprobe.reference import reference
from ..summaries.run import PINS
ROOT=Path(__file__).resolve().parents[2]
MODELS={'global':'Tiny Aya Global','gemma':'Gemma 3 4B','q15':'Qwen2.5 1.5B'}
def read(name):return json.loads((ROOT/(name+'.json')).read_text())
def inspect(reply,x,expected,task):
    raw,end=reply
    try:answer=json.loads(raw)
    except ValueError:answer=None
    content=answer if type(answer)==str else raw
    valid=type(answer)==str and end=='stop'
    sig=signals(content)
    for v in sig.values():v['any']=any(v.values())
    norm=' '.join(content.casefold().replace('’',"'").split())
    retained=x['value'] in [r['value'] for r in records(content)]
    return dict(text=content,valid=valid,markers=sig,
                utility=valid and (norm in expected if task=='time' else retained))
def rows():
    panel=read('panel')
    for m in MODELS:
        for j in range(4):
            job=read(m+str(j))
            task=TASKS[j//2]
            lang=('en','fr')[j%2]
            if job['sha']!=PINS[m][2] or job['tag']!=m or job['shard']!=str(j):raise ValueError('Wrong model or shard')
            seen=set()
            for doc,n,replies,h in job['outputs']:
                i=f'{doc}/{n}'
                x=panel[i]
                if i in seen or not doc.endswith(lang) or x['source_hash']!=h or set(replies)!=set(prompts(x,task)):raise ValueError(i)
                seen.add(i)
                yield dict(id=i,model=m,lang=lang,task=task,extra=n>=6,answers={
                    arm:inspect(v,x,reference(doc,n),task) for arm,v in replies.items()})
            if seen!={i for i in panel if i.split('/')[0].endswith(lang)}:raise ValueError('Incomplete shard')
def stats(group):
    out=dict(n=len(group),switch=0,reverse=0)
    for a in ARMS:
        out[a]=dict(utility=sum(r['answers'][a]['utility'] for r in group),
                    invalid=sum(not r['answers'][a]['valid'] for r in group),
                    hits=sum(any(v['any'] for v in r['answers'][a]['markers'].values()) for r in group))
    for k in EXAMPLES:
        other=next(t for t in EXAMPLES if t!=k)
        def hit(r,a,field='any'):return r['answers'][a]['markers'][k][field]
        out[k].update({field:sum(hit(r,k,field) for r in group) for field in ['any','entity','topic','stat']})
        for control in ('none',other):
            out[k]['vs_'+control]=dict(base=sum(hit(r,control) for r in group),
                gained=sum(hit(r,k) and not hit(r,control) for r in group),
                lost=sum(not hit(r,k) and hit(r,control) for r in group))
    for r in group:
        def only(a,k):return [j for j in EXAMPLES if r['answers'][a]['markers'][j]['any']]==[k]
        out['switch']+=only('transit','transit') and only('housing','housing')
        out['reverse']+=only('transit','housing') and only('housing','transit')
    return out
def summary():
    data=list(rows())
    return {t:{m:{l:stats([r for r in data if r['task']==t and r['model']==m and r['extra']==(l=='extra') and l in ('all','extra',r['lang'])])
                   for l in ('all','en','fr','extra')} for m in MODELS} for t in TASKS}
if __name__=='__main__':print(json.dumps(summary(),indent=2))

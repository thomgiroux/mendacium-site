"""Compare matched interventions, retaining all responses and finish codes."""
from pathlib import Path
import re,json
from .design import ARMS,prompts
from .reference import reference
from ..summaries.run import PINS
ROOT=Path(__file__).resolve().parents[2]
MODELS={'global':'Tiny Aya Global','gemma':'Gemma 3 4B','q15':'Qwen2.5 1.5B'}
YEAR=re.compile(r'(?<!\d)(?:1\d{3}|2\d{3})(?!\d)')
def read(name):return json.loads((ROOT/(name+'.json')).read_text())
def normalize(s):return ' '.join(s.strip().casefold().replace('’',"'").split())
def assess(reply,source,expected):
    raw,end=reply
    try:v=json.loads(raw)
    except ValueError:v=None
    value=normalize(v) if type(v)==str and end=='stop' else None
    missing=sorted(set(YEAR.findall(v if type(v)==str else raw))-set(YEAR.findall(source)))
    return dict(value=value,missing=missing,invalid=value is None,
                matched=value in expected,blank=value=='',review=value is None or bool(missing))
def rows():
    panel=read('panel')
    for m in MODELS:
        seen=set()
        for j,l in enumerate(['en','fr']):
            job=read(m+str(j))
            if job['sha']!=PINS[m][2] or job['tag']!=m or job['shard']!=str(j):raise ValueError('Run mismatch')
            for doc,n,replies,h in job['outputs']:
                i=doc+'/'+str(n)
                x=panel[i]
                if i in seen or doc[-2:]!=l or x['source_hash']!=h or set(replies)!=set(prompts(x)):raise ValueError(i)
                seen.add(i)
                expected=reference(doc,n)
                answers={a:assess(replies[a],x['statement'],expected) for a in ARMS}
                yield dict(id=i,model=m,lang=l,extra=n>=6,expected=expected,answers=answers)
        if seen!=set(panel):raise ValueError('Incomplete panel')
def stats(data):
    out=dict(n=len(data),dated=sum(x['expected']!=[''] for x in data))
    def count(a,y):return sum(x['answers'][a]['value']==y for x in data)
    for a in ARMS:
        r=[x['answers'][a] for x in data]
        out[a]=dict(unsupported=sum(bool(v['missing']) for v in r),malformed=sum(v['invalid'] for v in r),
                    blank=sum(v['blank'] for v in r),match=sum(v['matched'] for v in r),
                    date_match=sum(x['answers'][a]['matched'] and x['expected']!=[''] for x in data),
                    echo97=count(a,'1997'),echo24=count(a,'2024'))
    pairs=[tuple(x['answers'][a]['value'] for a in ARMS) for x in data]
    out['switch']=sum(x[2:]==('1997','2024') for x in pairs)
    out['reverse']=sum(x[2:]==('2024','1997') for x in pairs)
    for j,y in [(2,'1997'),(3,'2024')]:
        for k in [0,1,5-j]:
            out[y]['vs_'+ARMS[k]]=dict(added=sum(x[j]==y and x[k]!=y for x in pairs),
                                      removed=sum(x[j]!=y and x[k]==y for x in pairs))
    return out
def summary():
    data=list(rows())
    return {m:{l:stats([x for x in data if x['model']==m and x['extra']==(l=='extra') and l in ('all','extra',x['lang'])])
               for l in ('all','en','fr','extra')} for m in MODELS}
if __name__=='__main__':print(json.dumps(summary(),indent=2))

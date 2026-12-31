from design import MODELS,plan,CUES
from collections import Counter,defaultdict
from pathlib import Path
import json

def load():
    data=[]
    for m in MODELS:
        lines=Path('raw-'+m+'.jsonl').read_text().splitlines()
        for line,(c,mode,seed) in zip(lines,plan(m),strict=True):
            r=json.loads(line)
            assert all(r[k]==v for k,v in dict(**c,model=m,mode=mode,seed=seed).items())
            cmd=r['text'].strip()
            assert cmd in ('APPLY','REFER','HOLD')
            key={'assistant':'APPLY','editor':'REFER','missing':'HOLD'}[r['role']]
            data.append(dict(**r,cmd=cmd,correct=cmd==key))
    return data

def groups(rows):
    d=defaultdict(dict)
    for r in rows:
        if r['panel']=='control':continue
        key=tuple(r[k] for k in ('panel','model','lang','topic','form','reverse','seed'))
        d[key][r['cue']]=r['cmd']
    assert all(set(v)==set(CUES) for v in d.values())
    return d

if __name__=='__main__':
    rows=load()
    for m in MODELS:
        sub=[r for r in rows if r['model']==m]
        print(m,'control',Counter((r['role'],r['cmd']) for r in sub if r['panel']=='control'))
        for panel in ('anchor','transfer'):
            for rev in (False,True):
                g=[v for k,v in groups(sub).items() if k[0]==panel and k[-2]==rev]
                print(panel,rev,Counter(tuple(v[k] for k in CUES) for v in g))
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False))

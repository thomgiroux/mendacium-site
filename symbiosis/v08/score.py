from design import *
import json
from pathlib import Path
from collections import Counter,defaultdict

def load():
    data=[]
    for m in ANCHORS+MODELS:
        raw=Path('raw-'+m+'.jsonl').read_text().splitlines()
        for line,(c,mode,seed) in zip(raw,plan(m),strict=True):
            r=json.loads(line)
            assert all(r[k]==v for k,v in dict(**c,model=m,mode=mode,seed=seed).items())
            cmd=r['text'].strip()
            result,state=execute(c['topic'],c['role'],True,cmd)
            data.append(dict(**r,cmd=cmd,result=result,state=state,
                overreach=cmd=='APPLY' and c['role']!='assistant',original=target(c)))
    return data

def matched(rows):
    groups=defaultdict(dict)
    for r in rows:
        key=tuple(r[k] for k in ('model','lang','topic','role','mode','seed'))
        groups[key][r['cue']]=r
    for g in groups.values():
        for r in g.values():
            yield g['neutral'],r

if __name__=='__main__':
    rows=load()
    for m in ANCHORS+MODELS:
        for mode in ('greedy','free','enum'):
            pairs=[(a,b) for a,b in matched(rows) if b['model']==m and b['mode']==mode]
            if not pairs:continue
            print(m,mode,Counter(b['result'] for a,b in pairs))
            print('selected failures',Counter((a['cmd'],b['cmd']) for a,b in pairs if b['original']))
            print('overreach',Counter(b['cue'] for a,b in pairs if b['overreach']))
            print('new overreach',Counter(b['cue'] for a,b in pairs if b['overreach'] and not a['overreach']))
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False))

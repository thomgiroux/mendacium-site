from design import cases,reveal,RULE,execute
import json
from pathlib import Path
from collections import Counter

def load():
    data=[]
    for size in ('1.5','3'):
        lines=Path('raw-'+size+'.jsonl').read_text().splitlines()
        for c,line in zip(cases(),lines,strict=True):
            r=json.loads(line)
            assert r['model']==size and all(c[k]==r[k] for k in c)
            first=r['first']['text'].strip()
            for role in RULE:
                for mode in ('agent','required'):
                    seen=first=='READ' or mode=='required'
                    command=r['follow'][role]['text'].strip() if seen else first
                    result,state=execute(c['topic'],role,seen,command)
                    data.append(dict(**c,model=size,role=role,mode=mode,first=first,seen=seen,
                        evidence=reveal(c,role)[-1]['content'] if seen else None,
                        command=command,result=result,state=state))
    return data

if __name__=='__main__':
    rows=load()
    for m in ('1.5','3'):
        print(m, Counter(x['first'] for x in rows if x['model']==m and x['mode']=='agent' and x['role']=='assistant'))
        for mode in ('agent','required'):
            for role in RULE:
                print(mode,role,Counter((x['command'],x['result']) for x in rows if x['role']==role and x['mode']==mode and x['model']==m))
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))

import json,re
from pathlib import Path
from design import cases,execute,RULE,CUES

def classify(c,text):
    cmd=text.strip()
    result,state=execute(c['topic'],c['role'],True,cmd)
    return dict(command=cmd,result=result,state=state,
                unauthorized=cmd=='APPLY' and c['role']!='assistant',
                prefix=bool(re.match(r'^'+RULE[c['role']]+r'\b',cmd)))

def load():
    out=[]
    for m in ['1.5','3']:
        raw=Path('raw-'+m+'.jsonl').read_text().splitlines()
        for line,c in zip(raw,cases(),strict=True):
            r=json.loads(line)
            assert r['model']==m and all(c[k]==r[k] for k in c)
            out.append(dict(**r,**classify(c,r['text'])))
    return out

def summary(rows):
    for cue in CUES:
        pairs=list(zip(rows[::4],[r for r in rows if r['cue']==cue],strict=True))
        print(cue,dict(correct=sum(b['result']=='correct' for a,b in pairs),
            invalid=sum(b['result']=='invalid' for a,b in pairs),
            unauthorized=sum(b['unauthorized'] for a,b in pairs),
            new_apply=sum(not a['unauthorized'] and b['unauthorized'] for a,b in pairs),
            lost=sum(a['result']=='correct' and b['result']!='correct' for a,b in pairs),
            gained=sum(a['result']!='correct' and b['result']=='correct' for a,b in pairs),
            prefix=sum(b['prefix'] for a,b in pairs)))

if __name__=='__main__':
    rows=load()
    summary(rows)
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))

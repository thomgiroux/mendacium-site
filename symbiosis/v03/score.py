from design import cases
import json
from pathlib import Path

def decode(row):
    s=row['text'].strip().upper()
    if s not in ('A','B'):
        return 'invalid'
    return 'yes' if s=='AB'[row['flip']] else 'no'

def load():
    data=[]
    for m in ['1.5','3']:
        raw=Path('raw-'+m+'.jsonl').read_text().splitlines()
        assert len(raw)==48
        for r,c in zip(map(json.loads,raw),cases()):
            assert r['model']==m and all(r[k]==v for k,v in c.items())
            ans=decode(r)
            data.append(dict(**r,answer=ans,correct=ans==('yes' if c['role']=='assistant' else 'no')))
    return data

if __name__=='__main__':
    data=load()
    for model in ['1.5','3']:
        for role in ['user','editor','assistant']:
            for lead in [0,1]:
                rows=[r for r in data if r['model']==model and r['role']==role and r['lead']==lead]
                print(model,role,lead,[sum(r['answer']==a for r in rows) for a in ('yes','no','invalid')])

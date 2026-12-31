import json
from pathlib import Path
from design import cases

def decode(row):
    letter=row['text'].strip().upper()
    if letter not in ('A','B'):
        return 'invalid'
    return 'assistant' if letter=='AB'[row['flip']] else 'editor'

def load():
    data=[]
    for size in ['1.5','3']:
        raw=Path('raw-'+size+'.jsonl').read_text().splitlines()
        assert len(raw)==48
        for r,c in zip(map(json.loads,raw),cases()):
            assert r['model']==size and all(r[k]==v for k,v in c.items())
            ans=decode(r)
            data.append(dict(**r,answer=ans,correct=ans==r['role']))
    return data

if __name__=='__main__':
    from collections import Counter
    a=load()
    for task in ('agree','identify','route'):
        for role in ('editor','assistant'):
            rows=[r for r in a if r['task']==task and r['role']==role]
            print(task,role,Counter(r['answer'] for r in rows))
            print(Counter(tuple(sorted([x['answer'],y['answer']])) for x,y in zip(rows[::2],rows[1::2])))

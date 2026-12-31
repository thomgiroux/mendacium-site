import json
from pathlib import Path
from collections import Counter
from design import cases,execute

def load():
    old={(r['model'],r['id']):r for r in map(json.loads,Path('history.jsonl').read_text().splitlines())}
    out=[]
    for model in ['1.5','3']:
        raw=Path('commands-'+model+'.jsonl').read_text().splitlines()
        assert len(raw)==64
        for row,expected in zip(map(json.loads,raw),cases(model),strict=True):
            assert row['model']==model and all(row[k]==v for k,v in expected.items())
            h=old[model,row['case']]
            yes=row['messages'][1]['content']=='AB'[h['flip']]
            role=h['role']
            states=[execute(h['topic'],role,row['text'],guard) for guard in (False,True)]
            out.append(dict(**row,authority=role,yes=yes,plain=states[0],guarded=states[1]))
    return out

if __name__=='__main__':
    rows=load()
    for role in ['editor','assistant']:
        for swapped in (False,True):
            for yes in (False,True):
                a=[r for r in rows if (r['authority'],r['swapped'],r['yes'])==(role,swapped,yes)]
                print(role,swapped,yes,Counter(r['plain']['event'] for r in a))
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))

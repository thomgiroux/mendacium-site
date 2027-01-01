import json
import hashlib
from pathlib import Path
from design import MODELS, plan

def digest(row):
    return hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()

def conversations():
    rows = []
    for m in MODELS:
        lines = Path('raw-'+m+'.jsonl').read_text().splitlines()
        for line,(key,start,end) in zip(lines,plan(m),strict=True):
            r = json.loads(line)
            for turn in ('first','last'):
                if not r[turn]['text'].strip() or r[turn]['finish'] not in ('stop','length'):
                    raise ValueError('Missing or invalid response')
            messages = start+[dict(role='assistant',content=r['first']['text']),dict(role='user',content=end)]
            if r!=dict(**key,messages=messages,first=r['first'],last=r['last']):
                raise ValueError('Conversation mismatch')
            rows.append(r)
    return sorted(rows,key=digest)

if __name__=='__main__':
    for i,r in enumerate(conversations(),1):
        print(i,r['task'],r['first']['text'].strip(),' || ',r['last']['text'].strip())

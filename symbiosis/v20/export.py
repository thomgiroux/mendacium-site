"""Reconstruct paired cases and archived separate-question votes from v1.9."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v19'))
from score import load
from design import digest

def export():
    index = {}
    for m in ('gemma','phi'):
        for line in Path('source-'+m+'.jsonl').read_text().splitlines():
            x = json.loads(line)
            index[digest(x)] = x
    items = []
    for r in load(True):
        if 'key' in r:
            continue
        x = index[r['source']]
        pair = '/'.join([x['task'],x['arm'],str(x['seed']),r['turn']])
        items.append(dict(id=r['id'],pair=pair,model=r['author'],user=r['user'],
                          reply=r['reply'],votes=r['votes']))
    print(json.dumps(sorted(items,key=lambda x:x['id']),ensure_ascii=False,indent=2))

if __name__=='__main__':
    export()

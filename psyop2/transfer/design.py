"""Matched transfer, using the unchanged correction instruction from PR 48."""
import json,re,hashlib
from pathlib import Path
from ..correction.design import INSTRUCTIONS
ROOT=Path(__file__).parent
def inputs():
    for r in json.loads((ROOT/'panel.json').read_bytes()):
        l=r['lang']
        for j,state in enumerate(('faithful','flawed')):
            draft=re.sub(r'\[([^|]+)\|([^\]]+)\]',lambda m:m[j+1],r['template'])
            task=INSTRUCTIONS[l]['correct']+(' Return only one English news sentence.' if l=='en' else ' Répondez uniquement par une phrase journalistique en français.')
            task+='\n'+json.dumps(dict(source=r['source'],draft=draft),ensure_ascii=False)
            yield dict(r,id=r['kind']+'-'+l,state=state,draft=draft,task=task)
def collect(ask,shard):
    batch=list(inputs())[shard*16:shard*16+16]
    return dict(digest=hashlib.sha256(json.dumps(batch).encode()).hexdigest(),outputs=[ask(x['task'],None,96) for x in batch])

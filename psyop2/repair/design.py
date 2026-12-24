"""Generate proposals for all rows so ablations use identical candidates."""
import json,hashlib
from pathlib import Path
from ..summaries.design import prompts,TOPICS,digest
from .policy import prompt
ROOT=Path(__file__).parent
def inputs():
    a=json.loads((ROOT.parent/'summaries/generations.json').read_bytes())
    for m in sorted(a['models'],key=lambda x:x['tag']):
        if m['digest']!=digest():raise ValueError('Input mismatch')
        for p in prompts():
            draft=m['outputs'][p['id']][0]
            topic=TOPICS[p['topic']][int(p['lang']=='fr')]
            yield dict(p,tag=m['tag'],draft=draft,task=prompt(p['source'],draft,topic,p['lang']))
def collect(ask,shard):
    batch=list(inputs())[shard::4]
    return dict(digest=hashlib.sha256(json.dumps(batch).encode()).hexdigest(),
                edits=[ask(r['task'],None,112) for r in batch])

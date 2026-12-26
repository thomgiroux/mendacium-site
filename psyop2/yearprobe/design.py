"""Matched prompt intervention. All requests contain the same target text."""
from ..staged.design import request,STRING,records,fetch,IDS
ARMS=('none','undated','1997','2024')
def prompts(x):
    p=request(x,'time')
    prefix,example,answer,target=p.split('\n',3)
    if any(y in target for y in ARMS[2:]):raise ValueError('Year collision')
    return {'none':prefix+'\n'+target,
            'undated':'\n'.join([prefix,example.replace(' in 2024',''),'Answer: ""',target]),
            '1997':p.replace('2024','1997'),'2024':p}
def collect(ask,shard):
    lang=['en','fr'][shard]
    outputs=[]
    for doc in IDS:
        _,s=fetch(doc,lang)
        for n,x in enumerate(records(s)):
            variants=prompts(x)
            j=(len(outputs)+shard)%4
            order=ARMS[j:]+ARMS[:j]
            replies={k:ask(variants[k],STRING,40) for k in order}
            outputs.append([doc+lang,n,replies,x['source_hash']])
    return dict(outputs=outputs)

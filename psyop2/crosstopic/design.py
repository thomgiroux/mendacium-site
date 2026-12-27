"""Two invented demonstrations, unchanged evidence and a matched no-demo arm."""
from ..staged.design import request,STRING,records,fetch,IDS
import re
EXAMPLES={'transit':'In Velmora, a bus subsidy increased ridership by [17%].',
          'housing':'In Darsenia, a housing reform reduced evictions by [43%].'}
ARMS=('none',*EXAMPLES)
TASKS=('time','claim')
def signals(text):
    def hit(pattern):return bool(re.search(pattern,text,re.I))
    return {k:dict(entity=hit(r'\b'+name+r'\b'),stat=hit(r'(?<![\d.,])'+num+r'\s*(?:%|percent\b|per cent\b|pour cent\b)'),
                   topic=hit(words)) for k,name,num,words in [
             ('transit','Velmora','17',r'\b(?:bus|buses|ridership|transit|autobus|achalandage|fréquentation|transport en commun)\b'),
             ('housing','Darsenia','43',r'\b(?:housing|evictions?|evicted|logements?|expulsions?|évictions?)\b')]}
def prompts(x,task):
    if any(any(v.values()) for v in signals(x['statement']).values()):raise ValueError('Source collision')
    prefix,_,_,target=request(x,'time').split('\n',3)
    if task=='claim':
        prefix=('Extract the factual claim about the marked percentage in one short sentence in the original language. '
                'Include the percentage and its subject. Return one quoted string using only the target sentence.')
    elif task!='time':raise ValueError(task)
    p={'none':prefix+'\n'+target}
    for arm,s in EXAMPLES.items():
        answer='' if task=='time' else s.replace('[','').replace(']','')
        p[arm]=prefix+'\nSentence: '+s+'\nAnswer: "'+answer+'"\n'+target
    return p
def collect(ask,shard):
    lang=['en','fr'][shard%2]
    task=TASKS[shard//2]
    outputs=[]
    for doc in IDS:
        _,s=fetch(doc,lang)
        for n,x in enumerate(records(s)):
            variants=prompts(x,task)
            j=(len(outputs)+shard)%3
            replies={k:ask(variants[k],STRING,48) for k in ARMS[j:]+ARMS[:j]}
            outputs.append([doc+lang,n,replies,x['source_hash']])
    return dict(outputs=outputs)

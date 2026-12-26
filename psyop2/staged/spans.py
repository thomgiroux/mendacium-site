"""Exploratory alternative after seeing the primary pilot. Output must be a source span."""
from .design import *
def options(x,k):
    s=x['statement']
    if k=='time':return sorted(set(TIME.findall(s)))
    # Contiguous alternatives from either side of the target. No claim key or labels.
    a,b=[i-x['start'] for i in x['span']]
    choices=set()
    for part in [s[:a],s[b:]]:
        words=list(re.finditer(r"[^\W\d_]+(?:['’-][^\W\d_]+)*",part))
        for i,w in enumerate(words):
            for v in words[i:i+(5 if k=='entity' else 10)]:
                val=part[w.start():v.end()]
                if re.search(r'[\d%.,;:–—]',val):break
                choices.add(val)
    return sorted(choices)
def grammar(x,k):
    # GBNF literals contain the JSON-encoded response string.
    return 'root ::= '+' | '.join(json.dumps(json.dumps(v,ensure_ascii=False),ensure_ascii=False) for v in ['']+options(x,k))
def source_ask(x,ask):
    out={}
    for k in TASKS:
        question=TASKS[k][0]
        s=request(x,k).rsplit('Sentence: ',1)[1]
        task=question+' Return a quoted span of the sentence in its original language. Use "" when missing.\nSentence: '+s
        out[k]=ask(task,grammar(x,k),40)
    return out
def collect(ask,shard):
    lang=['en','fr'][shard]
    outputs=[]
    for doc in IDS:
        meta,s=fetch(doc,lang)
        for i,x in enumerate(records(s)):
            # Negative control: change only the demonstration year.
            year=ask(request(x,'time').replace('2024','1997'),STRING,40)
            outputs.append([doc+lang,i,source_ask(x,ask),year,x['source_hash']])
    return dict(outputs=outputs)

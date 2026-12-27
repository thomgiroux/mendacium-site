"""Reorder two original spans. Normalize only boundary punctuation and initial case."""
from ..exceptions.design import PANEL,passage,TASKS,STRING
import re
FRONT={'pickup','delivery'}
# Moving these can change a pronoun's referent or the scope of a second condition.
SECONDARY={'instructions','refund'}
def variants(i,text):
    s=text.removesuffix('.')
    if i in FRONT:
        a,b=s.split(', ',1)
    else:
        m=re.search(r' (?:unless|à moins |sauf )',s)
        if not m:raise ValueError(i)
        b,a=s[:m.start()].rstrip(','),s[m.start()+1:]
    def join(x,y):
        return x[0].upper()+x[1:]+', '+y[0].lower()+y[1:]+'.'
    return {'first':join(a,b),'last':join(b,a)}
def collect(ask,shard):
    lang=('en','fr')[shard%2]
    outputs=[]
    for j,i in enumerate(PANEL):
        if j%2!=shard//2:continue
        texts=variants(i,passage(i,lang))
        order=('first','last') if (j//2+shard)%2==0 else ('last','first')
        outputs.append([i,{k:ask(TASKS[lang]+'\n\n'+texts[k],STRING,160) for k in order}])
    return dict(outputs=outputs)

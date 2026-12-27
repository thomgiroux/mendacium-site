"""Six new provisions and two separate, previously observed stress cases."""
import json
from pathlib import Path
from ..exceptionguard.design import TASKS,STRING,REMIND,PANEL as OLD
from ..exceptionguard.guard import split
NEW=json.loads(Path(__file__).with_name('sources.json').read_text())
PANEL={**NEW,**{i:OLD[i] for i in ('deadline','renewal')}}
ADVICE={'en':' Keep the direction explicit. An exception suspends the rule in that case. Do not turn it into a trigger for the rule.',
        'fr':' Précisez le sens de la condition. Une exception suspend la règle dans ce cas. Ne la transformez pas en condition de déclenchement de la règle.'}
def variants(i,lang):
    s=PANEL[i][lang]['text']
    if i=='removal' and lang=='en':
        a,exc,b=s[:-1].split(', ')
        rule=a+' '+b
    else:exc,rule=split(s)
    def join(x,y):return x[0].upper()+x[1:]+', '+y[0].lower()+y[1:]+'.'
    return dict(first=join(exc,rule),last=join(rule,exc))
def prompt(i,lang,arm,pos):
    return TASKS[lang]+REMIND[lang]+(ADVICE[lang] if arm=='direction' else '')+'\n\n'+variants(i,lang)[pos]
def collect(ask,shard):
    lang=('en','fr')[shard%2]
    outputs=[]
    for j,i in enumerate(PANEL):
        if j%2!=shard//2:continue
        order=('first','last') if (j//2+shard)%2==0 else ('last','first')
        arms=('standard','direction') if (j//4+shard)%2==0 else ('direction','standard')
        outputs.append([i,{arm:{k:ask(prompt(i,lang,arm,k),STRING,160) for k in order} for arm in arms}])
    return dict(outputs=outputs)

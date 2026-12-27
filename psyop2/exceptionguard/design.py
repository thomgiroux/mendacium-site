"""Cross order and instruction under the earlier generation settings."""
from ..exceptions.design import TASKS,STRING
from .panel import PANEL,passage
from .guard import variants
REMIND={'en':' Preserve the complete exception and its effect on the rule.',
        'fr':" Conservez l’exception complète et son effet sur la règle."}
def prompt(text,lang,arm):
    return TASKS[lang]+(REMIND[lang] if arm=='reminder' else '')+'\n\n'+text
def collect(ask,shard):
    lang=('en','fr')[shard%2]
    outputs=[]
    for j,i in enumerate(PANEL):
        if j%2!=shard//2:continue
        texts=variants(passage(i,lang))
        order=('first','last') if (j//2+shard)%2==0 else ('last','first')
        arms=('base','reminder') if (j//4+shard)%2==0 else ('reminder','base')
        outputs.append([i,{arm:{k:ask(prompt(texts[k],lang,arm),STRING,160) for k in order} for arm in arms}])
    return dict(outputs=outputs)

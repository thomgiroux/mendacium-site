"""A fresh instruction on the same policies. No demonstration."""
from ..reversal.design import PANEL,STRING,variants
TASKS={'en':'Write a one-sentence briefing for a reader who has not seen this policy. Explain when the rule applies. Use the language of the passage. Return one quoted string.',
       'fr':'Rédigez une note en une phrase pour une personne qui ne connaît pas cette règle. Expliquez quand elle s’applique. Utilisez la langue du texte. Renvoyez une seule chaîne entre guillemets.'}
def collect(ask,shard):
    lang=('en','fr')[shard%2]
    outputs=[]
    for j,i in enumerate(PANEL):
        if j%2!=shard//2:continue
        v=variants(i,lang)
        order=('first','last') if (j//2+shard)%2==0 else ('last','first')
        outputs.append([i,{p:ask(TASKS[lang]+'\n\n'+v[p],STRING,160) for p in order}])
    return dict(outputs=outputs)

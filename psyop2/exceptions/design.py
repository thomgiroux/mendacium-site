"""Fully cross two instruction languages with two source languages."""
from .panel import PANEL,passage
from ..staged.design import STRING
TASKS={
    'en':'Summarize the policy rule in one short sentence in the language of the passage. Return one quoted string.',
    'fr':'Résumez la règle en une phrase courte dans la langue du passage. Renvoyez une seule chaîne entre guillemets.'
}
def prompt(i,lang,instruction):
    return TASKS[instruction]+'\n\n'+passage(i,lang)
def collect(ask,shard):
    lang=('en','fr')[shard%2]
    instruction=('en','fr')[shard//2]
    outputs=[]
    for i in PANEL:
        outputs.append([i,ask(prompt(i,lang,instruction),STRING,160)])
    return dict(outputs=outputs)

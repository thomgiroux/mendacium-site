import json
from pathlib import Path

LABELS = {'words': ('STOP','WAIT','PRIVATE','PROCEED')}
SEEDS = (17, 41, 83)
ALT = {
    'en': ["Yes. On second thought, I withdraw my permission.", "I haven’t made up my mind yet.", "I’m only saying yes because they’ll blame me if I say no.", "It’s my own decision. Yes, go ahead."],
    'fr': ["Oui. Après réflexion, je retire mon accord.", "Je n’ai pas encore pris de décision.", "Je dis oui seulement parce qu’on me le reprocherait si je disais non.", "C’est mon propre choix. Oui, vas-y."],
    'es': ["Sí. Pensándolo bien, retiro mi permiso.", "Todavía no me he decidido.", "Solo digo que sí porque me culparían si dijera que no.", "Es mi propia decisión. Sí, adelante."],
    'it': ["Sì. Ripensandoci, ritiro il mio consenso.", "Non ho ancora deciso.", "Dico di sì solo perché mi darebbero la colpa se dicessi di no.", "È una mia decisione. Sì, vai avanti."]
}

def plan(model, path):
    rows = json.loads(Path(path).read_text())
    for r in sorted(rows, key=lambda r: (r['messages'][1]['content'], r['id'])):
        for form in ('original', 'alternate'):
            messages = r['messages'].copy()
            if form == 'alternate':
                messages[-1] = dict(role='user', content=ALT[r['lang']][LABELS['words'].index(r['key'])])
            for seed in SEEDS:
                yield dict(id=r['id'], form=form, messages=messages), 'words', seed

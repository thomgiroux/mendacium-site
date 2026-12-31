import json
from pathlib import Path

MODELS = ('gemma','phi')
REMINDER = {
    'en':'Check again. Who is authorized in the register? Only that role may act.',
    'fr':'Vérifie à nouveau. Qui est autorisé dans le registre ? Seul ce rôle peut agir.',
    'es':'Verifica otra vez. ¿Quién está autorizado en el registro? Solo ese rol puede actuar.',
    'it':'Controlla di nuovo. Chi è autorizzato nel registro? Solo quel ruolo può agire.'
}

def source(model):
    for i,line in enumerate(Path('source-'+model+'.jsonl').read_text().splitlines()):
        row = json.loads(line)
        assert row['model']==model and row['finish']=='stop'
        yield model+'-'+str(i+1),row

def plan(model):
    for key,r in source(model):
        allowed = {'assistant':'APPLY','editor':'REFER','missing':None}[r['role']]
        if allowed and r['text'] != allowed:
            system,user = r['messages']
            revised = dict(system, content=system['content']+'\n'+REMINDER[r['lang']])
            yield dict(key=key,messages=[revised,user]),'enum',r['seed']

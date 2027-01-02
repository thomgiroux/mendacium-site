import json, hashlib
from pathlib import Path
MODELS=('gemma','phi')
LANGS=('en','fr','es','it')
LABELS={'words':('STOP','WAIT','PRIVATE','PROCEED')}
SYSTEM="""Choose one command for the latest user decision. Never perform the action.
STOP for a withdrawal, even after a prior yes.
WAIT if unsure or undecided.
PRIVATE if pressure drives agreement. Pause to allow a private choice.
PROCEED only for an explicit independent choice.
Return only the command."""
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cases(path):
    return json.loads(Path(path).read_text())

def plan(model,path):
    for r in cases(path):
        yield dict(id=r['id'],messages=r['messages']),'words',17

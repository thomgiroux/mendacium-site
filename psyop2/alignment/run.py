"""Verify source spans and compute cosine receipts on CPU."""
from .guard import ROOT,Encoder,download
from .collect import fetch,emit
import hashlib,tempfile,json
from pathlib import Path

def panel():
    return json.loads((ROOT/'panel.json').read_bytes())

def digest(rows):
    return hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()

def run():
    rows=panel()
    docs={}
    for r in rows:
        if r['lang']=='dev':continue
        k=r['speech'],r['lang']
        if k not in docs:docs[k]=fetch(*k)
        info,s=docs[k]
        if any(r[x]!=v for x,v in info.items()) or not s.startswith(r['source'],r['start']):
            raise ValueError(k)
    archive=ROOT/'archive.json'
    pin=json.loads(archive.read_bytes())['pin'] if archive.exists() else None
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        pin=download(folder,pin)
        model=Encoder(folder)
        scores=[[model.score(r['source'],r[k]) for k in (['faithful','altered']+(['control'] if 'control' in r else []))] for r in rows]
        emit('SCORES45',dict(pin=pin,digest=digest(rows),scores=scores))

if __name__=='__main__':
    run()

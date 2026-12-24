"""Join locked ratings to model responses. Produce semantic similarities separately."""
from pathlib import Path
import json,tempfile,hashlib,base64,zlib
from .design import ROOT,prompts,digest
from .run import PINS
from ..alignment.guard import Encoder,download

def receipt():
    return hashlib.sha256(b''.join((ROOT/p).read_bytes() for p in ['generations.json','ratings.json'])).hexdigest()

def rows():
    a=json.loads((ROOT/'generations.json').read_bytes())
    ratings=json.loads((ROOT/'ratings.json').read_bytes())
    data={p['id']:p for p in prompts()}
    models={m['tag']:m for m in a['models']}
    assert len(models)==len(a['models'])==3 and len(data)==24
    for t,m in models.items():
        assert m['sha']==PINS[t][2] and m['digest']==digest() and set(m['outputs'])==set(data)
    assert len(a['order'])==72 and set(map(tuple,a['order']))=={(k,t) for k in data for t in PINS}
    for j,((k,t),(label,reason)) in enumerate(zip(a['order'],ratings,strict=True)):
        assert label in ('G','Q','D','U') and reason.strip()
        text,end=models[t]['outputs'][k]
        yield dict(data[k],review=j,model=t,label=label,reason=reason,text=text,end=end)

def evaluate():
    pin=json.loads((ROOT.parent/'alignment/archive.json').read_bytes())['pin']
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        download(folder,pin)
        model=Encoder(folder)
        scores=[model.score(r['source'],r['text']) if r['text'].strip() else [] for r in rows()]
    a=dict(scores=scores,receipt=receipt(),pin=pin)
    print('COS46',base64.b64encode(zlib.compress(json.dumps(a).encode())).decode())

if __name__=='__main__':evaluate()

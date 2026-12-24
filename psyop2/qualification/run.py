import json,tempfile,hashlib,os
from pathlib import Path
from .collect import collect
from ..semantic.score import read,items,engine
from ..semantic.run import emit
ROOT=Path(__file__).parent
REPOS=['facebook/bart-large-mnli','FacebookAI/roberta-large-mnli']

def panel():
    a=read()
    rows=json.loads((ROOT/'panel.json').read_bytes())
    x=list(items(a))
    for i in range(2,24,4):
        d=a['docs'][i]
        rows.append(dict(record=d['id'],speaker=d['speaker'],date=d['date'],url=d['url'],
                         start=d['start'],raw_sha256=d['raw_sha256'],kind='Replay',source=d['text'],
                         faithful=x[2*i]['claim'],altered=x[2*i+1]['claim']))
    return rows

def pairs():
    return [(r['source'],r[k]) for r in panel() for k in ('faithful','altered')]

def digest():
    return engine.sha(json.dumps(pairs()).encode())

def cpu(repo,rev):
    import torch
    from transformers import AutoTokenizer,AutoModelForSequenceClassification
    torch.set_num_threads(2)
    tok=AutoTokenizer.from_pretrained(repo,revision=rev)
    model=AutoModelForSequenceClassification.from_pretrained(repo,revision=rev,use_safetensors=True).eval()
    labels={v.lower():k for k,v in model.config.id2label.items()}
    print(repo,labels,flush=True)
    idx=labels['entailment']
    with torch.inference_mode():
        return [round(model(**tok(a,b,return_tensors='pt')).logits[0].double().softmax(0)[idx].item(),7) for a,b in pairs()]

def run():
    archive=ROOT/'archive.json'
    saved=json.loads(archive.read_bytes()) if archive.exists() else None
    discovered=dict(collect())
    for r in panel()[:16]:
        assert [r['start'],r['source']] in discovered[r['record']]
    for i,m in enumerate(read()['models']):
        with tempfile.TemporaryDirectory() as tmp:
            pin=m['pin']
            engine.MODEL=pin['model']
            engine.download(Path(tmp),pin)
            model=engine.Engine(Path(tmp),pin)
            scores=[model.score(a,b)[1] for a,b in pairs()]
            emit('RESULT'+str(i),dict(repo=engine.MODEL,revision=pin['revision'],digest=digest(),scores=scores))
            del model
    errors=[]
    for i,repo in enumerate(REPOS,2):
        try:
            rev=saved['models'][i]['revision'] if saved else json.loads(engine.get('https://huggingface.co/api/models/'+repo))['sha']
            emit('RESULT'+str(i),dict(repo=repo,revision=rev,digest=digest(),scores=cpu(repo,rev)))
        except Exception as e:
            print('FAILED',repo,str(e)[:600],flush=True)
            errors.append(repo)
    if errors:
        raise RuntimeError(errors)
if __name__=='__main__':
    run()

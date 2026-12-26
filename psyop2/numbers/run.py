from pathlib import Path
import json,sys,os,hashlib
from .guard import PAT,rival
ROOT=Path(__file__).parent
def items():
    for r in json.loads((ROOT/'panel.json').read_text()):
        s=r['source']
        m=list(PAT.finditer(s))
        foil=r['foil'].replace('.',',')+' %' if r['lang']=='fr' else r['foil']+'%'
        for i,t in enumerate(r['templates']):
            correct=t.replace('@',m[i].group())
            swap=rival(s,correct)
            donor=m[1-i]
            absent=s[:donor.start()]+foil+s[donor.end():]
            for arm,a,b in [('correct',s,correct),('swap',s,swap),('removed',absent,swap),('foil',s,t.replace('@',foil))]:
                yield dict(topic=r['topic'],lang=r['lang'],target=i,arm=arm,source=a,claim=b,url=r['url'])
def digest():
    return hashlib.sha256(json.dumps(list(items())).encode()).hexdigest()
def scorer(tag):
    import torch
    from transformers import AutoTokenizer,AutoModelForSequenceClassification
    pin=json.loads((ROOT/'pins.json').read_text())[tag]
    repo,rev=pin['repo'],pin['revision']
    torch.set_num_threads(2)
    tok=AutoTokenizer.from_pretrained(repo,revision=rev)
    model=AutoModelForSequenceClassification.from_pretrained(repo,revision=rev,use_safetensors=True).eval()
    idx={v.lower():k for k,v in model.config.id2label.items()}['entailment']
    @torch.inference_mode()
    def score(a,b):
        t=tok(a,b,return_tensors='pt')
        if t.input_ids.shape[1]>512:raise ValueError('Input too long')
        return round(model(**t).logits[0].double().softmax(0)[idx].item(),7)
    return score
if __name__=='__main__':
    tag=sys.argv[1]
    f=scorer(tag)
    print('RESULT52='+json.dumps(dict(tag=tag,digest=digest(),scores=[f(x['source'],x['claim']) for x in items()],run=os.getenv('GITHUB_RUN_ID'),**json.loads((ROOT/'pins.json').read_text())[tag])))

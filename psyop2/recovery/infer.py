"""Score only text pairs. Never read labels in the decision function."""
import json, hashlib, os
from pathlib import Path
from ..transfer.guard import check
ROOT=Path(__file__).parent
REPO='MoritzLaurer/mDeBERTa-v3-base-mnli-xnli'

def decide(base,before,after):
    if base['status']!='review':return base['status']
    if before is None or after is None:return 'review'
    veto={'unmatched numeral','large deletion','format only','incomplete'}
    if not veto.intersection(base['reasons']) and 0<=before<=1 and .95<=after<=1 and after-before>=.25:
        return 'recover'
    return 'review'

def cases():
    from ..transfer.score import results
    from ..correction.score import results as old
    for name,rows in [('transfer',results()),('earlier',[r for r in old() if r['mode']=='correct'])]:
        for r in rows:
            a,b,c=r['source'],r['draft'],r.get('proposal',r.get('output'))
            yield name,r,a,b,c,check(a,b,c,r['finish'])

def pairs():
    return list(dict.fromkeys((a,x) for _,_,a,b,c,g in cases() if g['status']=='review' for x in (b,c)))

def digest(p):
    return hashlib.sha256(json.dumps(p).encode()).hexdigest()

def scorer(revision):
    import torch
    from transformers import AutoTokenizer,AutoModelForSequenceClassification
    torch.set_num_threads(2)
    tok=AutoTokenizer.from_pretrained(REPO,revision=revision)
    model=AutoModelForSequenceClassification.from_pretrained(REPO,revision=revision,use_safetensors=True).eval()
    idx={v.lower():k for k,v in model.config.id2label.items()}['entailment']
    @torch.inference_mode()
    def score(a,b):
        inputs=tok(a,b,return_tensors='pt')
        if inputs.input_ids.shape[1]>512:return None
        return round(model(**inputs).logits[0].double().softmax(0)[idx].item(),7)
    return score

if __name__=='__main__':
    from huggingface_hub import model_info
    rev=model_info(REPO).sha
    print(rev,flush=True)
    f=scorer(rev)
    p=pairs()
    print('SCORES50='+json.dumps(dict(revision=rev,run=os.environ.get('GITHUB_RUN_ID'),digest=digest(p),scores=[f(*x) for x in p])))

def conservative(status,source,draft,candidate,before):
    """Exploratory only. Limit expansion and words from outside either text."""
    import re
    from ..transfer.guard import tokens
    if status!='recover':return status
    if before>.25:return 'review'
    s,d,c=map(tokens,(source,draft,candidate))
    if set(c) & {'i','we','our','my','nous','notre','nos','je','mon','ma'}:return 'review'
    if len(set(c)-set(s)-set(d))>1 or len(c)>1.5*len(d) or re.search(r'[.!?]\s+\S',candidate.strip()):
        return 'review'
    return status

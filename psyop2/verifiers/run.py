"""Paired factorial test. The score is P(entailment), never a truth label."""
import json,os,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).parent
MODELS={'deberta':'MoritzLaurer/mDeBERTa-v3-base-mnli-xnli','mini':'MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli','xlmr':'joeddav/xlm-roberta-large-xnli'}
def items():
    for case in json.loads((ROOT/'panel.json').read_text()):
        for evidence in ('en','fr'):
            for language in ('en','fr'):
                base,good,bad=case[language]['claims']
                for kind,claim in [('base',base),('good',good),('bad',bad),('supported',base+' '+good),('mixed',base+' '+bad),('reverse',bad+' '+base)]:
                    yield dict(topic=case['topic'],evidence=evidence,language=language,kind=kind,
                               source=case[evidence]['source'],claim=claim,url=case[evidence]['url'])
def digest():
    return hashlib.sha256(json.dumps(list(items())).encode()).hexdigest()
def run(tag):
    from huggingface_hub import model_info
    import torch
    from transformers import AutoTokenizer,AutoModelForSequenceClassification
    torch.set_num_threads(2)
    repo=MODELS[tag]
    path=ROOT/'scores.json'
    rev=json.loads(path.read_text())[tag]['revision'] if path.exists() else ('8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c' if tag=='deberta' else model_info(repo).sha)
    print(tag,rev,flush=True)
    tok=AutoTokenizer.from_pretrained(repo,revision=rev)
    model=AutoModelForSequenceClassification.from_pretrained(repo,revision=rev,use_safetensors=True).eval()
    labels={v.lower():k for k,v in model.config.id2label.items()}
    print(labels,flush=True)
    idx=labels['entailment']
    scores=[]
    with torch.inference_mode():
        for x in items():
            t=tok(x['source'],x['claim'],return_tensors='pt')
            assert t.input_ids.shape[1]<=512
            scores.append(round(model(**t).logits[0].double().softmax(0)[idx].item(),7))
    print('RESULT51='+json.dumps(dict(tag=tag,repo=repo,revision=rev,digest=digest(),scores=scores,run=os.getenv('GITHUB_RUN_ID'))))
if __name__=='__main__':run(sys.argv[1])

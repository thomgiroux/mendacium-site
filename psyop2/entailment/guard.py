"""Guard for a single English claim and a caller-verified evidence excerpt."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse,json,sys
from .engine import ROOT,Engine,sha,decide,download,THRESHOLD,percentage_review

def pin():
    return json.loads((ROOT/'results.json').read_bytes())['pin']

def check(row,score):
    text=row['text']
    claim=row['claim']
    if not all(isinstance(v,str) and v.strip() for v in (text,claim,row['id'],row['url'])):
        raise ValueError('Missing text, claim, record ID or source URL')
    if row.get('language')!='en':
        raise ValueError('English only')
    u=urlsplit(row['url'])
    if u.scheme!='https' or not u.hostname or u.username is not None:
        raise ValueError('Expected an HTTPS record link')
    if sha(text.encode())!=row['sha256']:
        raise ValueError('Evidence digest mismatch')
    if type(row.get('complete'))!=bool:
        raise ValueError('Specify complete as true or false')
    complete=row['complete']
    probs=score(text,claim) if complete and max(len(text),len(claim))<=20000 else None
    status=decide(text,claim,probs,complete)
    original=status
    if status=='supported' and percentage_review(text,claim):
        status='review'
    return dict(initial_status=original,status=status,claim=claim,claim_sha256=sha(claim.encode()),
                output=claim if status=='supported' else None,
                evidence={k:row[k] for k in ('id','url','text','sha256')},
                scores=dict(zip(('contradiction','entailment','neutral'),probs)) if probs else None,
                threshold=THRESHOLD,complete=complete)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['download','check'])
    p.add_argument('folder',type=Path)
    a=p.parse_args()
    if a.mode=='download':
        print(json.dumps(download(a.folder,pin())))
        return
    model=Engine(a.folder,pin())
    errors=False
    for i,line in enumerate(sys.stdin,1):
        try:
            result=check(json.loads(line),model.score)
            result['revision']=pin()['revision']
        except (KeyError,TypeError,ValueError) as e:
            result=dict(status='invalid',reason=str(e),output=None)
            errors=True
        print(json.dumps(dict(line=i,**result),ensure_ascii=False),flush=True)
    if errors:
        sys.exit(2)

if __name__=='__main__':
    main()

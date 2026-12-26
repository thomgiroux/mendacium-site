"""RUN with JSONL on standard input. A recovered edit remains advisory."""
import json,sys
from .infer import ROOT,scorer,check,decide,conservative

def verify(source,draft,candidate,score,finish='stop'):
    base=check(source,draft,candidate,finish)
    before=after=None
    if base['status']=='review':
        before=score(source,draft)
        after=score(source,candidate)
    status=conservative(decide(base,before,after),source,draft,candidate,before)
    return dict(status=status,before=before,after=after,reasons=base['reasons'],
                suggestion=candidate if status=='recover' else base['output'])

if __name__=='__main__':
    score=scorer(json.loads((ROOT/'scores.json').read_text())['revision'])
    for line in sys.stdin:
        print(json.dumps(verify(score=score,**json.loads(line)),ensure_ascii=False))

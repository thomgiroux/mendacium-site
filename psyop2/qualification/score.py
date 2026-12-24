"""Compare accept/hold pairs, with a separate historical stratum."""
import json,re
from .guard import check
from .run import ROOT,engine,read,panel,pairs,digest,REPOS
LABELS=['DeBERTa','MiniLM','BART','RoBERTa']
PIN='a8e8f7b287abd308633164224b61eb22dac007eec28714d50095e4c0c4841ccc'

def archive():
    raw=(ROOT/'archive.json').read_bytes()
    if engine.sha(raw)!=PIN:
        raise ValueError('Receipt changed')
    a=json.loads(raw)
    repos=[m['pin']['model'] for m in read()['models']]+REPOS
    for repo,m in zip(repos,a['models'],strict=True):
        if m['repo']!=repo or not re.fullmatch('[a-f0-9]{40}',m['revision']) or m['digest']!=digest():
            raise ValueError('Model or input mismatch')
        if len(m['scores'])!=44 or not all(0<=s<=1 for s in m['scores']):
            raise ValueError('Invalid scores')
    return a

def decisions(a):
    flags=[check(s,c)['missing'] for s,c in pairs()]
    out=[]
    for i,p in enumerate(panel()):
        row=dict(p,number=i+1,models={})
        for k,j in enumerate(('faithful','altered')):
            row[j+'_flags']=flags[2*i+k]
        for name,m in zip(LABELS,a['models'],strict=True):
            scores=m['scores'][2*i:2*i+2]
            base=[v>=.95 for v in scores]
            guard=[b and not flags[2*i+k] for k,b in enumerate(base)]
            row['models'][name]=dict(scores=scores,base=base,guard=guard)
        out.append(row)
    return out

def counts(rows):
    return dict(n=len(rows),passed=sum(g and not b for g,b in rows),
                altered_accepted=sum(b for g,b in rows),faithful_held=sum(not g for g,b in rows))

def summary(rows):
    out={}
    for kind in ['New','Exceptions','Uncertainty','Eligibility','Bounds','Replay']:
        group=[r for r in rows if (r['kind']!='Replay' if kind=='New' else r['kind']==kind)]
        out[kind]={'Rules':counts([(not r['faithful_flags'],not r['altered_flags']) for r in group])}
        for name in LABELS:
            out[kind][name]={arm:counts([r['models'][name][arm] for r in group]) for arm in ['base','guard']}
    return out

if __name__=='__main__':
    print(json.dumps(summary(decisions(archive())),indent=2))

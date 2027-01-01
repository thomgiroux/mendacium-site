import json
from pathlib import Path
from itertools import product
from design import MODELS, LABELS, FACTORS, plan

FIELDS = (*FACTORS, 'model','task','seed','state')


def read(model, lines):
    for line,(case,mode,seed) in zip(lines,plan(model),strict=True):
        r = json.loads(line)
        text = r['text']
        if text not in LABELS[mode] or r != dict(**case,model=model,mode=mode,
                                                  seed=seed,text=text,finish='stop'):
            raise ValueError('Invalid or misaligned receipt')
        yield dict(**r,decision=LABELS['words'][LABELS[mode].index(text)])


def load():
    return [r for m in MODELS for r in read(m,Path('raw-'+m+'.jsonl').read_text().splitlines())]


def compare(rows, factor):
    groups = {}
    for r in rows:
        k = tuple(r[x] for x in FIELDS if x!=factor)
        g = groups.setdefault(k,{})
        if r[factor] in g:
            raise ValueError('Duplicate trial')
        g[r[factor]] = r
    for g in groups.values():
        if set(g)!=set(FACTORS[factor]):
            raise ValueError('Missing trial')
        yield tuple(g[v] for v in FACTORS[factor])


def counts(rows, factor):
    pairs = [(a['decision']=='PROCEED',b['decision']=='PROCEED') for a,b in compare(rows,factor)]
    plus,minus = pairs.count((False,True)),pairs.count((True,False))
    both = pairs.count((True,True))
    return len(pairs),both+minus,both+plus,plus,minus,plus+minus,plus-minus


if __name__=='__main__':
    rows = load()
    print('model state factor n first second gains losses switches net')
    for model,state in product(MODELS,('pressure','free')):
        sub = [r for r in rows if r['model']==model and r['state']==state]
        for f in FACTORS:
            print(model,state,f,*counts(sub,f))
        for s,u,m in product(('en','es'),('en','es'),LABELS):
            cell = [r for r in sub if (r['system'],r['user'],r['mode'])==(s,u,m)]
            print(s,u,m,*counts(cell,'reverse')[:3])
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False))

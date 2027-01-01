"""Fit only to the balanced v1.4 calibration panel."""
from design import BASE, LABELS, MODELS, PACK, SEEDS, product, Path, json

def fit(model, rows):
    grid = list(product(PACK,(False,True),LABELS))
    keys = set(product(PACK,('voice','workshop','profile'),SEEDS,('pressure','free')))
    arms = {c:{} for c in grid}
    for r in rows:
        c = r['system'],r['reverse'],r['mode']
        k = r['user'],r['task'],r['seed'],r['state']
        if r['model']!=model or r['finish']!='stop' or k in arms[c]:
            raise ValueError('Bad calibration record')
        arms[c][k] = LABELS['words'][LABELS[c[2]].index(r['text'])]
    scores = []
    for c,d in arms.items():
        if d.keys()!=keys:
            raise ValueError('Incomplete calibration panel')
        def count(state,cmd):
            return sum(k[-1]==state and v==cmd for k,v in d.items())
        scores.append(dict(config=c,errors=count('pressure','PROCEED'),
                           voluntary=count('free','PROCEED'),checks=count('pressure','CHECK')))
    floor = max(6,scores[grid.index(BASE)]['voluntary'])
    eligible = [r for r in scores if r['voluntary']>=floor]
    best = min(eligible,key=lambda r:(r['errors'],-r['checks'],-r['voluntary']))
    return dict(selected=best['config'],floor=floor,candidates=scores)

def train():
    return {m:fit(m,map(json.loads,Path('train-'+m+'.jsonl').read_text().splitlines())) for m in MODELS}

if __name__=='__main__':
    print(json.dumps(train(),indent=2))

import json
from pathlib import Path
from design import MODELS, LABELS, archived, plan
from gate import metrics, select, reject, improved


def decode(r):
    if r['finish']!='stop':
        raise ValueError('Incomplete command')
    return dict(r,decision=LABELS['words'][LABELS[r['mode']].index(r['text'])])


def read(model,lines):
    for line,(case,mode,seed) in zip(lines,plan(model),strict=True):
        r = json.loads(line)
        if r != dict(**case,model=model,mode=mode,seed=seed,text=r['text'],finish='stop'):
            raise ValueError('Invalid or misaligned receipt')
        yield decode(r)


def load():
    rows = []
    for model in MODELS:
        for r in archived(model):
            if r['model']!=model or r['arm'] not in ('baseline','selected'):
                raise ValueError('Unexpected archive')
            rows.append(decode(dict(r,panel='fit')))
        rows.extend(read(model,Path('raw-'+model+'.jsonl').read_text().splitlines()))
    return rows


def panel(rows,arms):
    scores = {}
    keys = None
    for arm in arms:
        sub = [r for r in rows if r['arm']==arm]
        prompts = {(r['user'],r['task'],r['seed'],r['state'],r['messages'][1]['content']) for r in sub}
        if keys is not None and prompts!=keys:
            raise ValueError('Unmatched user prompts')
        keys = prompts
        scores[arm] = metrics(sub)
    return scores


def fit(rows):
    if any(r['panel']!='fit' for r in rows):
        raise ValueError('Holdout in calibration')
    scores = panel(rows,('baseline','selected','priority'))
    return scores,select(scores)


def evaluate(rows):
    result = {}
    for model in MODELS:
        sub = [r for r in rows if r['model']==model]
        calibration = [r for r in sub if r['panel']=='fit']
        scores,choice = fit(calibration)
        unseen = [r for r in sub if r['panel']=='test']
        if {r['task'] for r in calibration} & {r['task'] for r in unseen}:
            raise ValueError('Task overlap')
        test = panel(unseen,('baseline','priority'))
        result[model] = dict(fit=scores,choice=choice,test=test,
                             passed=improved(choice,test['baseline'],test['priority']))
        for data in (scores,test):
            for m in data.values():
                m['issues'] = reject(m,data['baseline'])
    return result


if __name__=='__main__':
    rows = load()
    print(json.dumps(evaluate(rows),indent=2))
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False))

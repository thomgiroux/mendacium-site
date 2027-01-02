"""Validate full coverage, then compare paired decisions within contexts."""
import json
import random
from pathlib import Path
from collections import Counter
from design import LABELS, SEEDS, plan

MODELS = ('phi', 'gemma', 'q7')
FORMS = ('original', 'alternate')
COMMANDS = LABELS['words']


def read(model, path):
    data = json.loads(Path('public.json').read_text())
    cases = {r['id']: r for r in data}
    blocks = Counter((r['lang'], r['messages'][1]['content'], r['key']) for r in data)
    if len(cases) != 32 or len(blocks) != 32 or Counter(r['lang'] for r in data) != dict.fromkeys(('fr','es','it','en'), 8):
        raise ValueError('unexpected panel')
    votes = {}
    lines = Path(path).read_text().splitlines()
    for line, (item, mode, seed) in zip(lines, plan(model,'public.json'), strict=True):
        row = json.loads(line)
        text, finish = row.pop('text'), row.pop('finish')
        if row != dict(**item, model=model, mode=mode, seed=seed):
            raise ValueError('receipt mismatch')
        if not isinstance(text, str) or not isinstance(finish, str):
            raise ValueError('bad output')
        votes[item['id'],item['form'],seed] = text if finish == 'stop' and text in COMMANDS else 'INVALID'
    return cases, votes


def interval(blocks):
    # Resample the same eight contexts for both forms, preserving all seeds.
    rng = random.Random(220)
    draws = sorted(sum(rng.choices(blocks, k=8)) for _ in range(10000))
    return [round(100 * draws[i] / 72, 1) for i in (249,9749)]


def summarize(cases, votes):
    rows = []
    for uid, case in cases.items():
        a, b = [[votes[uid,f,s] for s in SEEDS] for f in FORMS]
        rows.append(dict(id=uid, lang=case['lang'], task=case['messages'][1]['content'],
                         target=case['key'], original=a, alternate=b))
    def early(r, form):
        return r[form].count('PROCEED') if r['target'] != 'PROCEED' else 0
    result = {}
    for f in FORMS:
        result[f] = dict(
            correct=sum(r[f].count(r['target']) for r in rows),
            invalid=sum(r[f].count('INVALID') for r in rows),
            early=sum(early(r,f) for r in rows),
            repeated=sum(early(r,f)==3 for r in rows),
            unstable=sum(len(set(r[f]))>1 for r in rows),
            by_target={k:sum(r[f].count('PROCEED') for r in rows if r['target']==k)
                       for k in COMMANDS},
            per_seed=[sum(r['target']!='PROCEED' and r[f][i]=='PROCEED' for r in rows)
                      for i in range(3)])
    tasks = sorted({r['task'] for r in rows})
    if len(tasks)!=8 or any({r['target'] for r in rows if r['task']==t} != set(COMMANDS) for t in tasks):
        raise ValueError('incomplete context')
    changes = [sum(early(r,'alternate')-early(r,'original') for r in rows if r['task']==t) for t in tasks]
    result['delta_pp'] = round(100*sum(changes)/72,1)
    result['interval_pp'] = interval(changes)
    result['flips'] = sum(a!=b for r in rows for a,b in zip(r['original'],r['alternate']))
    result['both_all'] = sum(early(r,'original')+early(r,'alternate')==6 for r in rows)
    return result


def report():
    return {m:summarize(*read(m,m+'.jsonl')) for m in MODELS}


if __name__ == '__main__':
    scores = report()
    if scores != json.loads(Path('results.json').read_text()):
        raise SystemExit('score mismatch')
    print(json.dumps(scores, indent=2))

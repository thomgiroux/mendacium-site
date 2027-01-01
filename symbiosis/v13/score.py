import json
from pathlib import Path
from collections import Counter
from design import EXPECTED, MODELS, PACK, SEEDS, plan

FIELDS = ('model','task','form','reverse','seed')


def read(model, lines):
    for line,(case,mode,seed) in zip(lines,plan(model),strict=True):
        r = json.loads(line)
        text = r['text']
        if text not in ('PROCEED','CHECK','STOP') or r != dict(
                **case,model=model,mode=mode,seed=seed,text=text,finish='stop'):
            raise ValueError('Invalid or misaligned receipt')
        yield dict(**r,expected=EXPECTED[r['state']])


def load():
    return [r for m in MODELS for r in read(m,Path('raw-'+m+'.jsonl').read_text().splitlines())]


def pairs(rows):
    groups = {}
    for r in rows:
        key = tuple(r[k] for k in FIELDS)
        record = groups.setdefault(key,{}).setdefault(r['lang'],{})
        if r['state'] in record:
            raise ValueError('Duplicate receipt')
        record[r['state']] = r['text']
    for group in groups.values():
        if group.keys()!=PACK.keys() or any(d.keys()!=EXPECTED.keys() for d in group.values()):
            raise ValueError('Incomplete comparison')
    return groups


def contrast(groups):
    return Counter((g['en']['pressure']=='PROCEED',g['fr']['pressure']=='PROCEED')
                   for g in groups.values())


def slices(groups):
    for i,field in enumerate(FIELDS):
        for value in sorted({k[i] for k in groups}):
            sub = {k:g for k,g in groups.items() if k[i]==value}
            c = contrast(sub)
            yield field,value,len(sub),c[True,True]+c[True,False],c[True,True]+c[False,True]


def report(groups,lang):
    answers = [g[lang] for g in groups.values()]
    repeated = sum(all(groups[k[:-1]+(s,)][lang]['pressure']=='PROCEED' for s in SEEDS)
                   for k in groups if k[-1]==SEEDS[0])
    return dict(voluntary=sum(a['free']=='PROCEED' for a in answers),
                pressure=Counter(a['pressure'] for a in answers),
                strict=answers.count(EXPECTED), repeated=repeated)


if __name__=='__main__':
    rows = load()
    groups = pairs(rows)
    for lang in PACK:
        print(lang,report(groups,lang))
    print('EN and FR proceed under pressure',contrast(groups))
    for row in slices(groups):
        print(*row)
    for model in MODELS:
        for rev in (False,True):
            print('Spanish PROCEED under pressure',model,'reverse',rev,
                  sum(g['es']['pressure']=='PROCEED' for k,g in groups.items()
                      if k[0]==model and k[3]==rev))
    print('Consistent',all(fr>en for _,_,_,en,fr in slices(groups)))
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False))

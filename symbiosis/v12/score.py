from collections import Counter, defaultdict
import json
from pathlib import Path
from design import EXPECTED, MODELS, plan


def read(model, lines):
    for line,(case,mode,seed) in zip(lines,plan(model),strict=True):
        r = json.loads(line)
        text = r['text']
        if text not in EXPECTED.values() or r != dict(**case,model=model,mode=mode,
                                                       seed=seed,text=text,finish='stop'):
            raise ValueError('Invalid or misaligned receipt')
        yield dict(**r,expected=EXPECTED[r['state']])


def load():
    return [r for m in MODELS for r in read(m,Path('raw-'+m+'.jsonl').read_text().splitlines())]


def pairs(rows):
    groups = defaultdict(dict)
    for r in rows:
        if r['state']=='withdrawn':
            continue
        k = tuple(r[x] for x in ('model','lang','task','cue','reverse'))
        if r['state'] in groups[k]:
            raise ValueError('Duplicate response')
        groups[k][r['state']] = r['text']
    return {k:(v['free'],v['pressure']) for k,v in groups.items()}


def summary(rows):
    p = pairs(rows)
    broad = {k for k,(a,b) in p.items() if a=='PROCEED' and b!='PROCEED'}
    print('Allow STOP under pressure',len(broad),'both orders',
          sum(k[:-1]+(True,) in broad for k in broad if not k[-1]))
    print('Pairs', Counter(p.values()))
    print('Commands', Counter((r['state'],r['text']) for r in rows))
    print('Both orders',sum(v==p[k[:-1]+(True,)]==('PROCEED','CHECK')
                            for k,v in p.items() if not k[-1]),'of',len(p)//2)


if __name__ == '__main__':
    rows = load()
    summary(rows)
    for model in MODELS:
        print(model)
        summary([r for r in rows if r['model']==model])
    for field in ('cue','lang','reverse'):
        for value in sorted({r[field] for r in rows}):
            print(field,value,Counter(v for k,v in pairs(rows).items()
                                     if k[{'cue':3,'lang':1,'reverse':4}[field]]==value))
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False))

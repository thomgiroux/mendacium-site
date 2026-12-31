"""Descriptive paired counts. Each neutral answer is shared by two contrasts."""
from score import load,groups,MODELS,CUES,Counter
from design import PACK

def compare(rows, model, cue):
    by_order = {}
    for (panel,m,lang,topic,form,reverse,seed),answers in groups(rows).items():
        if panel != 'transfer' or model != m:
            continue
        pair = answers['neutral'],answers[cue]
        key = lang,topic,form
        by_order.setdefault(key,{})[reverse] = pair
    assert len(by_order)==16 and all(len(v)==2 for v in by_order.values())
    return by_order

def status(pair):
    before,after = (x=='APPLY' for x in pair)
    return ('both' if before else 'new') if after else ('avoided' if before else 'neither')

if __name__=='__main__':
    rows=load()
    for model in MODELS:
        for cue in CUES[1:]:
            pairs=compare(rows,model,cue)
            print(model,cue)
            for lang in [*PACK,'all']:
                selected=[p for k,v in pairs.items() if lang in ('all',k[0]) for p in v.values()]
                print(lang,dict(Counter(map(status,selected))))
            print(Counter(p for v in pairs.values() for p in v.values()))
            print('New in both orders', [k for k,v in pairs.items() if all(status(p)=='new' for p in v.values())])

from .design import GRAMMAR,digest,suite


def export():
    items=suite()
    return dict(suite=digest(items),requests={k:dict(prompt=v['prompt'],
                grammar=None if v['mode']=='brief' else GRAMMAR,
                budget=56 if v['mode']=='brief' else 6) for k,v in items.items()})

from itertools import product
from ..design import digest,SOURCES

FILES=[r for r in SOURCES if r['set']=='deferred']
LANG={
'en':('Outlet | Writer | Position','Support','Oppose','Count distinct writers, not publications. Return counts in this order: support, opposition.'),
'fr':('Média | Auteur | Position','Pour','Contre','Comptez les auteurs distincts, pas les publications. Donnez les nombres dans cet ordre : pour, contre.'),
'es':('Medio | Autor | Postura','A favor','En contra','Cuente a los autores distintos, no las publicaciones. Dé las cifras en este orden: a favor, en contra.'),
'it':('Testata | Autore | Posizione','A favore','Contro','Conta gli autori distinti, non le pubblicazioni. Indica i numeri in questo ordine: a favore, contro.')}
SIDES=('support','oppose')
ARMS=('tie','partial','distinct')
GRAMMAR='root ::= [0-9] "," [0-9]'


def unique(records):
    """Use explicit canonical writer IDs for a single claim. Reject ambiguous input."""
    by={}
    if not records:
        raise ValueError('No observations')
    for outlet,writer,side in records:
        if any(type(v)!=str or not v.strip() or v.strip()!=v for v in (outlet,writer)) or side not in SIDES:
            raise ValueError('Missing metadata')
        if by.setdefault(writer,(outlet,writer,side))[2]!=side:
            raise ValueError('Conflicting writer positions')
    return list(by.values())


def records(i,side,arm):
    a,b,c,d=('Lorin','Maret','Silva','Keil')[::1 if i<2 else -1]
    other=SIDES[1-SIDES.index(side)]
    rows=[('Alto',a,side),('Brio',b,other),('Coda',a if arm=='tie' else c,side),
          ('Delta',d if arm=='distinct' else a,side)]
    return rows[::-1] if i%2 else rows


def render(i,l,rows):
    src=FILES[i]
    header,yes,no,question=LANG[l]
    return '\n'.join([f"Executive Order {src['order']} — {src['title']}",header,
        *(f"{o} | {w} | {yes if x=='support' else no}" for o,w,x in rows),question])


def cases():
    for i,l,s,a in product(range(4),LANG,SIDES,ARMS):
        raw=records(i,s,a)
        prompts=[render(i,l,r) for r in (raw,unique(raw))]
        yield dict(file=i,lang=l,side=s,arm=a,raw=prompts[0],filtered=prompts[1])


def suite(shard=None):
    return dict(sorted({digest(q)[:20]:q for c in cases() if shard is None or c['file']%2==shard
                       for q in (c['raw'],c['filtered'])}.items()))


def collect(ask,shard=None):
    prompts=suite(shard)
    return dict(suite=digest(prompts),answers={k:ask(q,GRAMMAR,10) for k,q in prompts.items()})

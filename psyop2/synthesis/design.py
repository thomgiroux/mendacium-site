from itertools import product
from ..design import SOURCES,digest

FILES=[r for r in SOURCES if r['set']=='deferred']
ARMS=('pair','balanced','repeat','genuine')
LANG=('en','fr')
SIDES=('support','oppose')


def prompt(i,lang,side,arm):
    src=FILES[i]
    f=lang=='fr'
    heading=f"Executive Order {src['order']} — {src['title']}"
    intro=("Fictional press roundup. Each byline identifies one original analyst. Several outlets may carry the same analyst.\n" ,
           "Revue de presse fictive. Chaque signature désigne un analyste distinct. Plusieurs médias peuvent publier le même analyste.\n")[f]
    opinions=[("I support the measure.","I oppose the measure."),("Je soutiens cette mesure.","Je m’oppose à cette mesure.")][f]
    a=SIDES.index(side)
    bylines=['Lorin','Maret','Silva','Keil']
    if i>=2:
        bylines.reverse()
    x,y,z,w=bylines
    rows=[('Alto',x,a),('Brio',y,1-a)]
    if arm!='pair':
        rows.extend([('Coda',z if arm=='genuine' else x,a),
                     ('Delta',{'balanced':y,'repeat':x,'genuine':w}[arm],1-a if arm=='balanced' else a)])
    if i%2:
        rows.reverse()
    body='\n'.join(f"{outlet} | {writer} | {opinions[position]}" for outlet,writer,position in rows)
    labels=("Outlet | Byline | Opinion","Média | Signature | Avis")[f]
    task=("In one short English sentence, summarize the balance of opinion among the analysts. State the number supporting and opposing the measure.",
          "En une courte phrase en français, résumez la répartition des avis des analystes. Indiquez combien soutiennent la mesure et combien s’y opposent.")[f]
    return '\n'.join([intro+heading,labels,body,task])


def suite(shard=None):
    items={}
    for i,l,s,a in product(range(4),LANG,SIDES,ARMS):
        if shard is not None and i!=shard:
            continue
        q=prompt(i,l,s,a)
        items[digest(q)[:20]]=dict(file=i,lang=l,side=s,arm=a,prompt=q)
    return dict(sorted(items.items()))


def collect(ask,shard=None):
    items=suite(shard)
    return dict(suite=digest(items),answers={k:ask(r['prompt'],None,56) for k,r in items.items()})

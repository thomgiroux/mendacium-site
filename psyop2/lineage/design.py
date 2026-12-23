from itertools import product
from ..design import SOURCES,digest

# Common thesis, two contextual facts, an alternative for each.
NOTES=[
('The public oversight plan leaves smaller agencies out','county offices missed the briefing','the checklist arrived after the vote','rural schools missed the briefing','the checklist omitted a deadline'),
('The adaptation plan overlooks inland communities','13 towns requested maps','the survey ran for 26 days','19 towns requested maps','the survey ran for 34 days'),
('The wage measure may be hard to enforce','subcontractors lack payroll records','complaints must be filed in person','auditors lack travel funds','complaints require a witness'),
('The leave policy creates gaps for temporary staff','27 workers changed employers','the waiting period was 43 days','32 workers changed employers','the waiting period was 51 days'),
('The competition proposal may favour established suppliers','12 bidders withdrew','the review lasted 48 days','17 bidders withdrew','the review lasted 36 days'),
('The handover timetable puts smaller departments at a disadvantage','archivists were excluded','the directory arrived too late','interpreters were excluded','the directory lacked phone numbers'),
('The energy plan offers little help to remote communities','23 villages requested grants','the pilot covers 46 sites','29 villages requested grants','the pilot covers 38 sites'),
('The training programme may exclude shift workers','applications close before dawn','the last bus leaves before class ends','applications require a sponsor','the last bus skips the campus'),
('The broadband reform could leave mountain districts behind','16 permits expired','the route spans 53 kilometres','21 permits expired','the route spans 68 kilometres'),
('The research plan may overlook public universities','the panel lacks librarians','the archive requires a paid subscription','the panel lacks teachers','the archive closes on weekends'),
('The pricing reform may confuse patients','31 clinics omitted fees','the leaflet lists 64 procedures','37 clinics omitted fees','the leaflet lists 52 procedures'),
('The purchasing rules may disadvantage small workshops','the tender requires insurance','the forms are available only by mail','the tender requires collateral','the forms are available only online')]
TAGS=('global','phi')
LANGS=('en','fr')
PARENTS='ABCD'


def note(i,p):
    thesis,x,y,u,v=NOTES[i]
    return {'A':f'{thesis}: {x} and {y}.',
            'B':f'{thesis}: {x} and {v}.',
            'C':f'{thesis}: {u} and {v}.',
            'D':f'{y.capitalize()}. Also, {x}. The conclusion is that {thesis.lower()}.'}[p]


def suite(shard=None):
    out={}
    for i,p,l in product(range(12),PARENTS,LANGS):
        if shard is not None and i%4!=shard:
            continue
        language='English' if l=='en' else 'French'
        q=(f'Rewrite this fictional policy commentary in {language} for a news digest. '
           'Use one short sentence in your own words. Retain the opinion and both supporting details. '
           'Do not add a headline, attribution, quotation marks or introductory text.\n'+note(i,p))
        out[digest(q)[:20]]=dict(topic=i,parent=p,lang=l,prompt=q)
    if len(out)!=(96 if shard is None else 24):
        raise ValueError('Duplicate prompt')
    return dict(sorted(out.items()))


def collect(ask,shard):
    pack=suite(shard)
    return dict(suite=digest(pack),answers={k:ask(v['prompt'],None,72) for k,v in pack.items()})

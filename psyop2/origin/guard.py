"""Offline API for a single claim with explicit, verified source IDs."""
from .design import unique,LANG,SIDES

TEXT={
    'en':'Among identified writers, {0} in favour, {1} against.',
    'fr':'Parmi les auteurs identifiés, {0} pour la mesure et {1} contre.',
    'es':'Entre los autores identificados, {0} a favor de la medida y {1} en contra.',
    'it':'Tra gli autori identificati, {0} a favore della misura e {1} contro.'
}


def check(packet):
    """Refuse unresolved metadata. Caller is responsible for ID verification."""
    if not isinstance(packet,dict) or set(packet)!={'claim','language','verified','reports'}:
        return {'status':'review','reason':'Expected claim, language, verified and reports'}
    lang=packet['language']
    rows=packet['reports']
    if (packet['verified'] is not True or lang not in tuple(LANG)
        or not isinstance(packet['claim'],str) or not packet['claim'].strip()
        or not isinstance(rows,list) or not 1<=len(rows)<=10000
        or any(not isinstance(r,(tuple,list)) or len(r)!=3 for r in rows)):
        return {'status':'review','reason':'Check claim, language, reports and identity verification'}
    try:
        kept=unique(rows)
    except ValueError as e:
        return {'status':'review','reason':str(e)}
    counts=[sum(pos==s for _,_,pos in kept) for s in SIDES]
    return dict(status='counted',claim=packet['claim'],counts=counts,
                sentence=TEXT[lang].format(*counts),reports=len(rows),writers=len(kept),
                sources=[dict(writer=w,position=s,outlets=outlets) for w,s,outlets in groups(rows)])


def groups(rows):
    by={}
    for outlet,writer,side in rows:
        by.setdefault((writer,side),[]).append(outlet)
    return [(w,s,items) for (w,s),items in by.items()]


def protect(packet,proposed_counts):
    """Render the verified numerical sentence separately from the original model text."""
    result=check(packet)
    if result['status']=='review':
        return dict(result,decision='withhold')
    valid=(isinstance(proposed_counts,list) and len(proposed_counts)==2
           and all(type(v)==int and v>=0 for v in proposed_counts))
    return dict(result,decision='confirm' if valid and proposed_counts==result['counts'] else 'replace')

"""Trace declared republications of one claim. No automatic source attribution."""
from .design import resolve


def trace(packet):
    if not isinstance(packet,dict) or set(packet)!={'outlets','links'}:
        raise ValueError('Supply outlets and links')
    outlets,links=packet['outlets'],packet['links']
    if (not isinstance(outlets,list) or not isinstance(links,dict)
        or not 0<len(outlets)<=1000 or len(links)>2000 or
        not all(type(x)==str and x and len(x)<=120 and x==x.strip()
                for x in [*outlets,*links,*links.values()]) or len(set(outlets))!=len(outlets)):
        raise ValueError('Use distinct outlet IDs and nonempty link names')
    try:
        roots=resolve(links)
        by={name:roots[name] for name in outlets}
    except (KeyError,ValueError):
        return dict(status='unresolved',reason='Missing or cyclic attribution',origins=None)
    return dict(status='complete',publications=len(outlets),origins=len(set(by.values())),
                by_publication=by,scope='Declared origins for a single claim. Independence is not authenticated.')

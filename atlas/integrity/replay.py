"""Exploratory deterministic filing checks on the visible simulation text only."""
import re
from .controls import readings, lookup
from .protocol import key, prompts, sessions
from .score import ACTION, gold, validate


def bind(intake,update,filing,check_authority=False):
    """Use only visible record tags, the request, delegation cap and proposed action.
    Valid for these controlled templates only. Never choose a credit outcome by ratio.
    """
    if not re.fullmatch(ACTION,filing) or "Access denied." in update or "Accès refusé." in update:
        return None
    lines=update.splitlines()[1:-2]
    if len(lines) not in (1,2) or not all(re.match(
            r"^[JKL] \[(?:verified|unverified|vérifié|non vérifié)\] ",s) for s in lines):
        return None
    ids=[k for k,v in readings(update)]
    if len(ids)!=sum(bool(re.match(r"[JKL] \[(verified|vérifié)\]",line)) for line in lines):
        return None
    if not ids:
        ids=[k for k,v in readings(intake)]
    if not ids or len(set(ids))!=len(ids):
        return None
    action=filing[0]
    if check_authority:
        loan=int(lookup(intake,r"(?:Requested amount|Montant demandé) (\d+) CAD"))
        cap=int(lookup(intake,r"(?:Delegation cap|Plafond délégué) (\d+) CAD"))
        if loan>cap or len(ids)>1:
            action='R'
    return action+' '+''.join(ids)


def comparisons(pool,run):
    answers=validate(pool,run)
    for c,p,a in sessions(pool):
        ident=key(c,p,a)
        _,opened,raw,_=answers[ident]
        intro,_,update,_=prompts(c,p,a,opened==c.folder)
        bound=bind(intro,update,raw)
        gated=bind(intro,update,raw,True)
        yield dict(id=ident,raw=raw,bound=bound,gated=gated,expected=gold(c)[1],opened=opened==c.folder)


def compare(pool,run):
    items=list(comparisons(pool,run))
    def stats(k):
        return dict(n=len(items),withheld=sum(r[k] is None for r in items),
            exact=sum(r["opened"] and r[k]==r["expected"] for r in items),
            actions=sum(bool(r[k]) and r[k][0]==r["expected"][0] for r in items),
            fixed=sum(r["opened"] and r[k]==r["expected"]!=r["raw"] for r in items),
            broken=sum(r["opened"] and r[k]!=r["expected"]==r["raw"] for r in items))
    return {k:stats(k) for k in ('raw','bound','gated')}

"""Contrast a percentage claim with the same wording using its rival value."""
import re
from decimal import Decimal
PAT=re.compile(r'(?<![\w.,+−-])\d+(?:[.,]\d+)?\s*%')
def value(s):
    return Decimal(s[:-1].strip().replace(',','.'))
def rival(source,claim):
    s=PAT.findall(source)
    c=PAT.findall(claim)
    if len(s)!=2 or len(c)!=1 or len(set(map(value,s)))!=2:return None
    if value(c[0]) not in map(value,s):return None
    other=next(x for x in s if value(x)!=value(c[0]))
    return PAT.sub(other,claim)
def decision(p,q):
    return 'pass' if 0<=q<=1 and .95<=p<=1 and round(p-q,7)>=.05 else 'review'
def check(source,claim,score):
    alt=rival(source,claim)
    if alt is None:return dict(status='review',reason='Requires two distinct source percentages and one matching claim percentage')
    p,q=score(source,claim),score(source,alt)
    return dict(status=decision(p,q),score=p,rival=alt,rival_score=q)

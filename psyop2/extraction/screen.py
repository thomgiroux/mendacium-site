"""Exploratory quality checks developed after inspecting the frozen run."""
import re,json,sys
from .engine import records,check,Decimal
YEAR=re.compile(r'\b(?:19|20|21)\d{2}\b')
WHEN=re.compile(r'\b(?:years?|decades?|months?|today|current|now|last|ago|an|ans|années?|mois|décennie|aujourd|désormais|actuel|actuellement)\b',re.I)
BREAK=re.compile(r'\s+[–—;]\s+|;\s*|,?\s+(?:but|whereas|while|mais|alors que|tandis que)\s+|,\s+(?=today|now|aujourd)',re.I)

def split_digit(x):
    return bool(re.search(r'\d\s+$',x['statement'][:x['span'][0]-x['start']]))

def clause(x):
    i=x['span'][0]-x['start']
    s=x['statement']
    left,right=0,len(s)
    for m in BREAK.finditer(s):
        if m.end()<=i:left=m.end()
        elif m.start()>i:
            right=m.start()
            break
    return s[left:right]

def screened(x,fields):
    if split_digit(x) or fields['status']!='candidate':return False
    time=fields['time'] or ''
    if '%' in fields['entity']+fields['measure']+time:return False
    if time and not (YEAR.search(time) or WHEN.search(time)):return False
    if not set(YEAR.findall(time))<=set(YEAR.findall(clause(x))):return False
    return True

def verify(text,claim):
    q=list(records(claim))
    if len(q)!=1 or split_digit(q[0]):return 'review'
    years=set(YEAR.findall(claim))
    if not years:
        if any(split_digit(x) for x in records(text) if x['value']==q[0]['value']):return 'review'
        return check(text,claim)
    parts=[clause(x) for x in records(text) if years<=set(YEAR.findall(clause(x))) and not split_digit(x)]
    if len(parts)!=1 or len(list(records(parts[0])))!=1:return 'review'
    return check(parts[0],claim)

if __name__=='__main__':
    for line in sys.stdin:
        d=json.loads(line)
        if 'claim' in d:print(json.dumps(verify(d['text'],d['claim'])))
        else:print(json.dumps([dict(x,review_split_digit=split_digit(x)) for x in records(d['text'])],ensure_ascii=False))

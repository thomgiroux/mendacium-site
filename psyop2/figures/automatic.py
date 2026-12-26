"""Strict EN/FR reporting sentences for new entities without an annotated ledger."""
import re,hashlib
from decimal import Decimal
UNITS={'%':'percent','percentage points':'percentage points','points de pourcentage':'percentage points',
       'cad':'CAD','usd':'USD','people':'people','personnes':'people'}
NAME=r"[a-zÀ-ÿ][a-zÀ-ÿ'’ -]{0,70}"
END=r'(?P<value>\d+(?:[.,]\d{1,2})?)\s*(?P<unit>%|percentage points|points de pourcentage|cad|usd|people|personnes)\.?'
PATTERNS=[
    rf"In (?P<time>\d{{4}}), (?P<entity>{NAME})['’]s (?P<measure>{NAME}) (?:was|stood at) {END}",
    rf"En (?P<time>\d{{4}}), (?P<measure>{NAME}) (?:de|du) (?P<entity>{NAME}) (?:était de|s'élevait à) {END}"]
def extract(text):
    for pattern in PATTERNS:
        m=re.fullmatch(pattern,text,re.I)
        if m:
            x={k:v.strip().casefold() for k,v in m.groupdict().items()}
            x['unit']=UNITS[x['unit']]
            x['value']=str(Decimal(x['value'].replace(',','.')))
            x['qualifier']='reported'
            x.update(span=[m.start('value'),m.end('unit')],quote=text[m.start('value'):m.end('unit')],
                     source_hash=hashlib.sha256(text.encode()).hexdigest())
            return x
    return None

def ledger(source):
    out=[]
    offset=0
    for line in source.splitlines(keepends=True):
        record=extract(line.rstrip('\r\n'))
        if not record:raise ValueError('Unrecognized source line')
        record['span']=[offset+i for i in record['span']]
        record['source_hash']=hashlib.sha256(source.encode()).hexdigest()
        out.append(record)
        offset+=len(line)
    return out

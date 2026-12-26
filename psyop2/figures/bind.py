"""Auditable matching against explicitly annotated evidence. No model calls."""
import re,json,sys,hashlib,unicodedata
from decimal import Decimal
from pathlib import Path
ROOT=Path(__file__).parent
FIELDS=('entity','time','unit','measure','qualifier')
NUM=re.compile(r'(?<![\w+.,−-])\d+(?:[.,]\d+)?\s*%')
def number(text):
    return str(Decimal(text.strip().rstrip('%').strip().replace(',','.')))

def index(source,annotations):
    """Annotations correspond to source percentages in reading order."""
    records=[]
    for m,meta in zip(NUM.finditer(source),annotations,strict=True):
        if any(not isinstance(meta.get(k),str) or not meta[k].strip() for k in FIELDS):raise ValueError('Missing field')
        if meta['unit']!='percent':raise ValueError('Unexpected unit')
        records.append(dict(meta,value=number(m.group()),span=list(m.span()),quote=m.group(),
                            source_hash=hashlib.sha256(source.encode()).hexdigest()))
    return records

def compare(records,claim):
    if not claim or not re.fullmatch(r'\d+(?:[.,]\d+)?',str(claim.get('value',''))):
        return dict(status='review',reason='Incomplete or unsupported claim')
    matches=[r for r in records if all(r[k]==claim.get(k) for k in FIELDS)]
    if len(matches)!=1:
        return dict(status='review',reason='Ambiguous or unmatched fields',differences=[
            [k for k in FIELDS if r[k]!=claim.get(k)] for r in records])
    record=matches[0]
    if Decimal(record['value'])==Decimal(number(str(claim['value']))):
        return dict(status='match',record=record)
    others=[r for r in records if Decimal(r['value'])==Decimal(number(str(claim['value'])))]
    return dict(status='review',reason='Reassigned percentage' if others else 'Value not supported',
                record=record,other_records=others)

def norm(s):
    return ' '.join(unicodedata.normalize('NFC',s).casefold().replace('’',"'").strip().rstrip('.').split())

def parse(claim,rules):
    text=norm(claim)
    hits=list(NUM.finditer(text))
    if len(hits)!=1:return None
    pattern=NUM.sub('@',text)
    options=[dict(r['fields'],value=number(hits[0].group())) for r in rules
             if any(re.fullmatch(p,pattern) for p in r['forms'])]
    return options[0] if len(options)==1 else None

def verify(source,claim,annotations=None):
    if annotations is None:
        from .automatic import ledger,extract
        try:records=ledger(source)
        except ValueError as exc:return dict(status='review',reason=str(exc))
        if isinstance(claim,str):claim=extract(claim)
        return dict(claim=claim,**compare(records,claim))
    records=index(source,annotations)
    if isinstance(claim,str):
        claim=parse(claim,json.loads((ROOT/'rules.json').read_text()))
    return dict(claim=claim,**compare(records,claim))

if __name__=='__main__':
    for line in sys.stdin:
        try:print(json.dumps(verify(**json.loads(line)),ensure_ascii=False))
        except (ValueError,TypeError,KeyError,AttributeError) as exc:
            print(json.dumps(dict(status='review',reason=str(exc))))

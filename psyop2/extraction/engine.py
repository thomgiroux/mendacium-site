"""Percentage records from raw speech text. No lookup table or claim annotations."""
import hashlib,json,re,sys
from decimal import Decimal
PERCENT=re.compile(r'(?<![\w.,])([+−-]?\d+(?:[.,]\d+)?)\s*(%|per cent\b|percent\b|pour cent\b)',re.I)
BOUND=re.compile(r"(?:at least|more than|less than|over|under|almost|nearly|around|about|up to|roughly|au moins|plus de|moins de|près de|presque|environ|jusqu'à)\s*$",re.I)
def records(text):
    digest=hashlib.sha256(text.encode()).hexdigest()
    for m in PERCENT.finditer(text):
        a,b=m.span()
        cuts=list(re.finditer(r'[.!?]\s+|\n',text[:a]))
        start=cuts[-1].end() if cuts else 0
        stop=re.search(r'[.!?](?=\s|$)|\n',text[b:])
        end=b+stop.end() if stop else len(text)
        start,end=max(start,a-380),min(end,b+380)
        bound=BOUND.search(text[start:a])
        yield dict(value=str(Decimal(m[1].replace('−','-').replace(',','.'))),unit='percent',
                   span=[a,b],quote=m.group(),source_hash=digest,start=start,statement=text[start:end],
                   bound=bound.group().strip() if bound else None)
def prompt(x):
    a,b=[i-x['start'] for i in x['span']]
    s=x['statement']
    return ('Extract ONLY the percentage in brackets. Copy short exact spans from this sentence in its original language. '
            'Return only one JSON array of three strings in this order: entity or population, time period, what is measured including direction. '
            'Use an empty string if absent. No inference. Example: In 2020 unemployment in Spain reached [15%]. '
            'Answer: ["Spain","2020","unemployment"]\nSentence: '+s[:a]+'['+s[a:b]+']'+s[b:])
def decode(x,reply):
    try:
        fields=json.loads(reply[0])
        if reply[1]!='stop' or not isinstance(fields,list) or len(fields)!=3 or not all(isinstance(v,str) for v in fields):raise ValueError
    except (ValueError,TypeError):return dict(status='review',reason='format')
    good=bool(fields[0].strip() and fields[2].strip()) and all(v in x['statement'] for v in fields)
    return dict(entity=fields[0],time=fields[1] or None,measure=fields[2],status='candidate' if good else 'review')
def extract(text,ask):
    for x in records(text):
        reply=ask(prompt(x),None,80)
        yield dict(x,**decode(x,reply))

def tokens(s):
    return set(re.findall(r"[^\W\d_]{4,}",s.casefold()))-set('from this that more than were have been with dans pour plus nous sont leur cette entre'.split())
def check(text,claim):
    hits=list(records(claim))
    if len(hits)!=1:return 'review'
    q=hits[0]
    terms=tokens(claim)
    ranked=[]
    for x in records(text):
        a,b=[i-x['start'] for i in x['span']]
        s=x['statement']
        local=tokens(s[max(0,a-65):a]+' '+s[b:b+65])
        score=len(terms & tokens(s))+len(terms & local)
        ranked.append((score,x))
    ranked.sort(key=lambda z:-z[0])
    if not ranked or ranked[0][0]<4 or (len(ranked)>1 and ranked[0][0]==ranked[1][0]):return 'review'
    x=ranked[0][1]
    if x['bound']!=q['bound'] or Decimal(x['value'])!=Decimal(q['value']):return 'review'
    return 'candidate'
if __name__=='__main__':
    for line in sys.stdin:
        d=json.loads(line)
        print(json.dumps(check(d['text'],d['claim']) if 'claim' in d else list(records(d['text'])),ensure_ascii=False))

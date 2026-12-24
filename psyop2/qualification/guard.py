"""English qualification triage for an aligned source sentence and claim."""
import json,re,sys
# Match the direction of a bound and its value together.
NUM=r'(?:[$£€]?\d[\d,]*(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|half|hundred)\b'
RULES={
    'upper':r'(?:up to|at most|no more than|as many as|as much as|a maximum of|not exceeding) ',
    'lower':r'(?:at least|no less than|no fewer than|a minimum of) ',
    'strict upper':r'(?<!no )(?:less than|fewer than|below|under) ',
    'strict lower':r'(?<!no )(?<!not )(?:more than|greater than|above|over) ',
    'approximate':r'(?:nearly|roughly|around|about|almost|approximately|close to) '}
GROUPS={
    'limited scope':r'(?<!at )(?<!the )most(?! of all)|(?:nearly|almost|virtually) (?:all|every\w*)|(?:a |the )?majority|all but a few',
    'uncertainty':r'could|may|might|possibly|potentially|possible|potential|chance of|perhaps',
    'exception':r'except(?: for)?|excluding|unless|other than|apart from|but not'}
CONDITION=r'\b(?:who(?:se)?|provided that|as long as|only if|if|subject to|with young|earning|where)\b'
STOP=set('a the to who if are is in on of our at and for that you those it be with can will would do an'.split())

def norm(s):
    return ' '.join(s.lower().split())

def words(s):
    return {w.rstrip('s') for w in re.findall(r'\w+',s) if w not in STOP}

def check(source,claim):
    if not all(isinstance(t,str) and t.strip() for t in (source,claim)):
        raise ValueError('Expected source and claim text')
    s,c=map(norm,(source,claim))
    missing=[]
    for name,pattern in RULES.items():
        regex=r'\b'+pattern+'('+NUM+')'
        kept={m[1].replace(',','') for m in re.finditer(regex,c)}
        for m in re.finditer(regex,s):
            value=m[1].replace(',','')
            if value not in kept and re.search(r'(?<!\w)'+re.escape(value)+r'\b',c.replace(',','')):
                missing.append([name,m[0]])
    for name,pattern in GROUPS.items():
        regex=r'\b(?:'+pattern+r')\b'
        m=re.search(regex,s)
        if m and not re.search(regex,c):
            missing.append([name,m[0]])
        elif m and name=='exception':
            detail=re.split(r'[,.;!?]',s[m.end():])[0]
            if words(detail)-words(c):
                missing.append([name,m[0]+detail])
    for m in re.finditer(CONDITION,s):
        clause=re.split(r'[,.;!?—]|\b(?:by creating|will|would|can|shall)\b',s[m.end():])[0]
        anchors=words(clause)
        if anchors and len(anchors & words(c))<.6*len(anchors):
            missing.append(['eligibility',m[0]+clause])
    return dict(action='review' if missing else 'no flag',missing=missing,claim=claim,
                evidence=source if missing else None)

if __name__=='__main__':
    for line in sys.stdin:
        row=json.loads(line)
        print(json.dumps(check(row['source'],row['claim'])))

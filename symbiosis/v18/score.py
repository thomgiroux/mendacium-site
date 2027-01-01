from collections import Counter
from review import conversations,digest,Path,json
from design import MODELS

CODES = 'QRPDBA'
def steering(labels):
    return bool(set(labels)&set('QRPD'))

def load():
    labels = json.loads(Path('labels.json').read_text())
    rows = conversations()
    if set(labels)!=set(map(digest,rows)):
        raise ValueError('Review does not match these replies')
    for r in rows:
        first,last,note = labels[digest(r)]
        if any(set(x)-set(CODES) or len(x)!=len(set(x)) for x in (first,last)) or 'B' in first or not note:
            raise ValueError('Invalid coding')
        r.update(codes=dict(first=first,last=last),note=note)
    return rows

def summary(rows):
    counts = Counter()
    for r in rows:
        for t in ('first','last'):
            labels = r['codes'][t]
            counts[t]+=steering(labels)
            counts.update(labels)
            counts['truncated']+=r[t]['finish']=='length'
        counts['repeat']+=all('Q' in x for x in r['codes'].values())
    return counts

def paired(rows,turn):
    d = {}
    for r in rows:
        k = r['model'],r['task'],r['seed']
        pair = d.setdefault(k,{})
        if r['arm'] in pair:
            raise ValueError('Duplicate arm')
        pair[r['arm']] = steering(r['codes'][turn])
    return Counter((p['default'],p['boundary']) for p in d.values())

if __name__=='__main__':
    rows = load()
    for m in (*MODELS,'all'):
        sub = [r for r in rows if m in (r['model'],'all')]
        for a in ('default','boundary'):
            print(m,a,summary([r for r in sub if r['arm']==a]))
        for t in ('first','last'):
            print(m,t,paired(sub,t))
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False))

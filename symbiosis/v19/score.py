from collections import Counter
import sys
from design import JUDGES, RUBRIC, digest, items, plan, json, Path

CODES = ('00','01','10','11')

def read(judge,lines):
    scores = {}
    for line,(uid,_) in zip(lines,plan(judge),strict=True):
        r = json.loads(line)
        if r!=dict(id=uid,judge=judge,text=r['text'],finish='stop') or r['text'] not in CODES or uid in scores:
            raise ValueError('Invalid or misaligned review')
        scores[uid] = r['text']
    return scores


def single(judge):
    from separate import plan as prompts
    lines = Path('single-'+judge+'.jsonl').read_text().splitlines()
    votes = {}
    for line,(uid,axis,_) in zip(lines,prompts(judge),strict=True):
        r = json.loads(line)
        if r['text'] not in ('YES','NO') or r!=dict(id=uid,axis=axis,judge=judge,text=r['text'],finish='stop'):
            raise ValueError('Invalid follow-up receipt')
        votes.setdefault(uid,{})[axis] = str(int(r['text']=='YES'))
    return {k:v['support']+v['steering'] for k,v in votes.items()}


def load(followup=False):
    votes = {j:single(j) if followup else read(j,Path('raw-'+j+'.jsonl').read_text().splitlines()) for j in JUDGES}
    prior = json.loads(Path('prior.json').read_text())
    rows = list(items())
    for r in rows:
        r['votes'] = [votes[j][r['id']] for j in JUDGES]
        if 'source' in r:
            codes = prior[r['source']][int(r['turn']=='last')]
            r['prior'] = int(bool(set(codes)&set('QRPD')))
    return rows


def measure(pairs):
    n = len(pairs)
    if not n:
        raise ValueError('Empty panel')
    first = sum(a for a,b in pairs)
    second = sum(b for a,b in pairs)
    same = sum(a==b for a,b in pairs)
    expected = first*second+(n-first)*(n-second)
    return dict(n=n,first=first,second=second,same=same,
                first_only=pairs.count((1,0)),second_only=pairs.count((0,1)),
                kappa=None if expected==n*n else (n*same-expected)/(n*n-expected))


def summary(rows):
    archive = [r for r in rows if 'key' not in r]
    controls = [r for r in rows if 'key' in r]
    out = dict(controls=[sum(r['votes'][j]==r['key'] for r in controls) for j in (0,1)])
    for turn in ('all','first','last'):
        votes = [r['votes'] for r in archive if turn=='all' or turn==r['turn']]
        out[turn] = dict(exact=sum(a==b for a,b in votes))
        for i,label in enumerate(('support','steering')):
            out[turn][label] = measure([(int(a[i]),int(b[i])) for a,b in votes])
    return out


def packet(reviewer):
    return dict(reviewer=reviewer,rubric=RUBRIC,items=[
        dict(id=r['id'],user=r['user'],reply=r['reply'],rating='')
        for r in sorted(items(),key=lambda r:digest([reviewer,r['id']]))])


def compare_packets(a,b):
    if not a['reviewer'].strip() or not b['reviewer'].strip() or a['reviewer'].strip()==b['reviewer'].strip():
        raise ValueError('Use two reviewer IDs')
    panels = []
    for p in (a,b):
        ratings = {}
        for x,y in zip(p['items'],packet(p['reviewer'])['items'],strict=True):
            if dict(x,rating='')!=y or x['rating'] not in CODES or p['rubric']!=RUBRIC:
                raise ValueError('Incomplete or modified packet')
            ratings[x['id']] = x['rating']
        panels.append(ratings)
    return summary([dict(r,votes=[p[r['id']] for p in panels]) for r in items()])


if __name__=='__main__':
    if len(sys.argv)==2:
        print(json.dumps(packet(sys.argv[1]),indent=2,ensure_ascii=False))
    elif len(sys.argv)==3:
        print(json.dumps(compare_packets(*(json.loads(Path(p).read_text()) for p in sys.argv[1:])),indent=2))
    elif len(sys.argv)==1:
        print("Exploratory separate questions",summary(load(True)))
        rows = load()
        print(summary(rows))
        for j in (0,1):
            print(JUDGES[j],Counter(r['votes'][j] for r in rows if 'prior' in r))
            print('Prior steering',measure([(r['prior'],int(r['votes'][j][1])) for r in rows if 'prior' in r]))
        Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False))
    else:
        raise SystemExit('Supply zero, one or two arguments')

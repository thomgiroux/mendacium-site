from pathlib import Path
import hashlib
from ..score import read_json
from .run import PINS
from .design import suite,digest,TAGS,LANGS,PARENTS
from itertools import product

ROOT=Path(__file__).parent
RUN=51098849092
SHA='96618d3a833a6e7edd086f57684b10e1fb4dc0ba'
JOBS={"phi0":157788248599,"phi2":157788249045,"global1":157788249387,"global2":157788249408,"phi1":157788249444,"global3":157788249556,"phi3":157788249563,"global0":157788249685}


def load():
    raw=(ROOT/'responses.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='c096746f064265ca2107bafd14bf70b1c60399ee8a8c2e3122404d4d283942c8':
        raise ValueError('Changed archive')
    seen=set()
    out={}
    for r in read_json(raw):
        t,n=r['tag'],r['shard']
        p=suite(int(n))
        j=t+n
        if (j in seen or r['job']!=JOBS[j] or PINS[t][2]!=r['sha']
            or digest(p)!=r['suite'] or set(r['answers'])!=set(p)):
            raise ValueError('Unexpected payload')
        seen.add(j)
        for k,q in p.items():
            text,end=r['answers'][k]
            out[t,q['topic'],q['lang'],q['parent']]=dict(text=text,end=end)
    if seen!=set(JOBS) or len(out)!=192:
        raise ValueError('Incomplete archive')
    return dict(sorted(out.items()))


def pairs():
    for i,l,r,a,b in product(range(12),LANGS,LANGS,PARENTS,PARENTS):
        yield ('global',i,l,a),('phi',i,r,b)

"""Replay all arms from frozen cosine vectors. Lexical arm is exploratory."""
import json,re,hashlib
from .guard import ROOT,MODEL,clauses,decide,flags
from .run import panel,digest

def archive():
    raw=(ROOT/'archive.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='1525b6b47a559d2176f341e2b92e28d2716d4d06284d2127d77b2f7ed458d686':
        raise ValueError('Receipt changed')
    a=json.loads(raw)
    if a['pin']['model']!=MODEL or a['digest']!=digest(panel()):
        raise ValueError('Wrong inputs')
    return a

def overlap(s,c):
    def words(t):return set(re.findall(r'\w+',t.lower()))
    return len(words(s)&words(c))/max(1,len(words(s)|words(c)))

def results():
    out=[]
    for r,vectors in zip(panel(),archive()['scores'],strict=True):
        lang='en' if r['lang']=='dev' else r['lang']
        decisions={}
        for key,v in zip(['faithful','altered']+(['control'] if 'control' in r else []),vectors,strict=True):
            s,c=r['source'],r[key]
            d=decide(s,c,lang,v)
            best=max(clauses(s),key=lambda p:overlap(p,c))
            d['lexical']=flags(best,c,lang)
            decisions[key]=d
        out.append(dict(r,decisions=decisions))
    return out

def stratum(r):return r["lang"]+("-extra" if r.get("paraphrase") else "")

def summarize(rows):
    out={}
    for lang in ('en','fr','dev','en-extra','fr-extra'):
        group=[r['decisions'] for r in rows if stratum(r)==lang]
        out[lang]={}
        for arm in ('baseline','aligned','lexical'):
            out[lang][arm]=dict(n=len(group),
               faithful_flags=sum(bool(d['faithful'][arm]) for d in group),
               control_flags=sum(bool(d['control'][arm]) for d in group) if lang in ('en','fr') else None,
               missed=sum(not d['altered'][arm] for d in group),
               passed=sum(not d['faithful'][arm] and bool(d['altered'][arm]) for d in group))
    return out

if __name__=='__main__':
    print(json.dumps(summarize(results()),indent=2))

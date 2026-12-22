"""No network or models required for lexical scoring."""
from collections import Counter
from math import log,sqrt
from itertools import product
import re
import unicodedata


def grams(text):
    text=' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',text).casefold()))
    return Counter(text[i:i+3] for i in range(len(text)-2))


def lexical(texts):
    values=[grams(t) for t in texts]
    df=Counter(g for v in values for g in v)
    out=[]
    for v in values:
        weights={g:(1+log(n))*(1+log((1+len(values))/(1+df[g]))) for g,n in v.items()}
        scale=sqrt(sum(w*w for w in weights.values())) or 1
        out.append({g:w/scale for g,w in weights.items()})
    return out


def digits(text):
    return set(re.findall(r'\d+',text))


def features(a,b,x,y,semantic=None):
    overlap=sorted(x.keys()&y.keys(),key=lambda k:(-x[k]*y[k],k))
    lex=round(sum(x[k]*y[k] for k in overlap),6)
    da,db=digits(a),digits(b)
    clash=bool(da and db and da!=db)
    result=dict(lexical=lex,shared_numbers=sorted(da&db),number_mismatch=clash)
    if semantic is not None:
        result.update(semantic=semantic,hybrid=round(.6*semantic+.4*lex-.25*clash,6))
    return result


def shortlist(texts,semantic=None):
    """All unordered pair scores. Return review leads without consolidating sources."""
    if not isinstance(texts,list) or not 2<=len(texts)<=100 or any(
        type(t)!=str or not 8<=len(t.strip())<=8000 for t in texts):
        raise ValueError('Supply 2 to 100 texts of 8 to 8000 characters')
    vectors=lexical(texts)
    out=[]
    for i,j in product(range(len(texts)),repeat=2):
        if i>=j:
            continue
        m=semantic[i][j] if semantic is not None else None
        f=features(texts[i],texts[j],vectors[i],vectors[j],m)
        out.append(dict(left=i+1,right=j+1,**f))
    return sorted(out,key=lambda r:-r.get('hybrid',r['lexical']))

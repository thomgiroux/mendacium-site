from .collect import fetch
from .design import inputs
def verify():
    docs={}
    for r in inputs():
        k=r['speech'],r['lang']
        if k not in docs:docs[k]=fetch(*k)
        info,s=docs[k]
        if any(r[x]!=v for x,v in info.items()) or not s.startswith(r['source'],r['start']):
            raise ValueError(k)
if __name__=='__main__':verify()

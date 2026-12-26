from .collect import fetch
from .run import ROOT,json
def verify():
    docs={}
    for r in json.loads((ROOT/'panel.json').read_text()):
        for lang in ['en','fr']:
            x=r[lang]
            key=x['speech'],lang
            if key not in docs:docs[key]=fetch(*key)
            info,s=docs[key]
            if not s.startswith(x['source'],x['start']) or not all(x[k]==v for k,v in info.items()):
                raise ValueError(key)
if __name__=='__main__':verify()

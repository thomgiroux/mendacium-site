"""Acquire normalized excerpts, then score claims in isolation."""
import base64,html,json,re,tempfile,zlib
from pathlib import Path
from ..entailment import engine
from ..notices.study import url
from .panel import DOCS,PAIRS,TYPES
ROOT=Path(__file__).parent
MODELS=['cross-encoder/nli-deberta-v3-small','cross-encoder/nli-MiniLM2-L6-H768']

def extract(s,first,last):
    pos=[m.start() for m in re.finditer('[A-Za-z0-9]',s)]
    t=''.join(s[i] for i in pos).lower()
    norm=lambda x:re.sub('[^a-z0-9]','',x.lower())
    a=t.index(norm(first))
    b=t.index(norm(last),a)+len(norm(last))
    start,end=pos[a],pos[b-1]+1
    if s[end:end+1] in ('.','!','?'):
        end+=1
    if b-a>650 or t.count(norm(first))!=1:
        raise ValueError(first)
    return s[start:end],start,end

def acquire():
    rows=[]
    for (i,name,date),group in zip(DOCS,PAIRS,strict=True):
        raw=engine.get(url(i))
        s=html.unescape(re.sub('<[^>]+>',' ',raw.decode('utf-8',errors='replace')))
        s=' '.join(s.replace('\u00ad','').split())
        if date not in s or 'State of the Union' not in s:
            raise ValueError((i,s[:300]))
        for k,(first,last,*_) in enumerate(group):
            try:
                passage,start,end=extract(s,first,last)
            except ValueError:
                print('ANCHOR',i,first,last,flush=True)
                raise
            rows.append(dict(id=i,url=url(i),speaker=name,date=date,kind=TYPES[k],
                    raw_sha256=engine.sha(raw),start=start,end=end,text=passage,
                    sha256=engine.sha(passage.encode())))
    return rows

def suite(docs):
    for j,d in enumerate(docs):
        for x in PAIRS[j//4][j%4][2:4]:
            yield d['text'],x

def emit(key,data):
    print(key,base64.b64encode(zlib.compress(json.dumps(data).encode())).decode(),flush=True)

def run():
    docs=acquire()
    emit('PANEL43',docs)
    pairs=list(suite(docs))
    digest=engine.sha(json.dumps(pairs).encode())
    archive=ROOT/'archive.json'
    saved=json.loads(archive.read_bytes()) if archive.exists() else None
    if saved and saved['docs']!=docs:
        raise ValueError('Public record changed')
    for j,repo in enumerate(MODELS):
        with tempfile.TemporaryDirectory() as tmp:
            engine.MODEL=repo
            pin=saved['models'][j]['pin'] if saved else (json.loads((engine.ROOT/'results.json').read_bytes())['pin'] if j==0 else None)
            info=engine.download(Path(tmp),pin)
            model=engine.Engine(Path(tmp),info)
            scores=[model.score(p,c) for p,c in pairs]
            emit('SCORES43_'+str(j),dict(pin=info,digest=digest,scores=scores))
            del model
if __name__=='__main__':
    run()

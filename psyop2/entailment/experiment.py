import base64,zlib,json,re,html,tempfile,sys
from pathlib import Path
from .engine import get,sha,download,Engine
from .panel import CASES,cases
from ..notices.study import url

def fetch(spec):
    suffix,day,topic,end,*_=spec
    i=202400000+suffix
    date=f'June {day}, 2024'
    raw=get(url(i))
    s=html.unescape(re.sub('<[^>]+>',' ',raw.decode('utf-8',errors='replace')))
    s=' '.join(s.replace('\u00ad','').split())
    if date not in s or 'Statement' not in s:
        raise ValueError((i,s[:200]))
    text=s.split(date,1)[1].strip()
    if end not in text:
        raise ValueError((i,text[:740]))
    passage=text[:text.index(end)+len(end)]
    if not 90<len(passage)<1500 or '\ufffd' in passage:
        raise ValueError((i,passage))
    return dict(id=i,url=url(i),date=date,topic=topic,raw_sha256=sha(raw),
                text=passage,sha256=sha(passage.encode()))

def prompt(text):
    return ('Write one concise standalone factual claim in English that paraphrases a key detail from this statement. Use only this text. Return just one sentence of at most 25 words.\n\n'+text)

def emit(name,value):
    print(name,base64.b64encode(zlib.compress(json.dumps(value).encode())).decode(),flush=True)

def collect(ask,shard):
    docs=[fetch(c) for c in CASES]
    emit('DOC42',docs)
    gen=[]
    for i,d in enumerate(docs):
        p=prompt(d['text'])
        text,end=ask(p,None,80)
        gen.append(dict(index=i,claim=text,end=end,kind='generated',prompt=sha(p.encode())))
    emit('GEN42',gen)
    with tempfile.TemporaryDirectory() as tmp:
        pin=download(Path(tmp))
        model=Engine(Path(tmp),pin)
        results=[]
        for r in cases(docs)+gen:
            a,b=docs[r['index']]['text'],r['claim']
            results.append([sha(json.dumps([a,b]).encode()),model.score(a,b)])
        emit('NLI42',dict(pin=pin,results=results))
    return dict(count=len(results))

"""Find candidate clauses in the six previously authenticated addresses."""
from ..semantic.score import read,engine
from ..semantic.run import emit
import html,re

def collect():
    for d in read()['docs'][::4]:
        raw=engine.get(d['url'])
        if engine.sha(raw)!=d['raw_sha256']:
            raise ValueError('Record changed')
        s=' '.join(html.unescape(re.sub('<[^>]+>',' ',raw.decode('utf-8',errors='replace'))).replace('\u00ad','').split())
        passages=[]
        for m in re.finditer(r'[^.!?]+[.!?]',s):
            t=m.group().strip()
            if 45<len(t)<340 and re.search(r'\b(except|unless|most|almost|nearly|only|without|if|who|could|might|may|estimated|estimate|up to|at least|more than|less than|under|over|as many as)\b',t,re.I):
                passages.append([s.index(t,m.start()),t])
        yield d['id'],passages

if __name__=='__main__':
    for i,p in collect(): emit('QUAL'+str(i),p)

"""Post-processing replay against the archived guided baseline."""
from collections import Counter
from ..attribution.score import evaluate as prior,MODELS,LANGS,ARMS
from ..attribution.design import audit
from .guard import bind,records,sha


def summarize(rows):
    flags=Counter(r['reason'] for r in rows)
    return dict(n=len(rows),raw=sum(r['raw_match'] for r in rows),
                bound=sum(r['bound_match'] for r in rows),
                both=sum(r['raw_match'] and r['bound_match'] for r in rows),
                held=sum(not r['output'] for r in rows),routes=dict(flags))


def evaluate():
    _,data,_=prior()
    rows=[]
    conflicts=0
    for r in data:
        v=bind(r['text'],r['id'],r['lang'],r['end'])
        ev=v.get('evidence',{})
        out=v['output']
        if out and (ev['id']!=r['id'] or ev['topic']!=r['name'] or
                    sha(ev['excerpt'].encode())!=ev['excerpt_sha256']):
            raise ValueError('Wrong binding')
        rows.append(dict(model=r['model'],lang=r['lang'],topic=r['topic'],arm=r['arm'],
                         id=r['id'],input=r['text'],end=r['end'],raw_match=r['traceable'],
                         output=out,reason=v['reason'],url=ev.get('url'),
                         excerpt_sha256=ev.get('excerpt_sha256'),prompt_hash=r['prompt_hash'],
                         bound_match=bool(out and audit(out,r['id'])['traceable'])))
        if r['arm']=='guided':
            for rec in records():
                if rec['id']!=r['id']:
                    conflicts+=bool(bind(r['text'],rec['id'],r['lang'],r['end'])['output'])
    guided=[r for r in rows if r['arm']=='guided']
    stats={a:summarize([r for r in rows if r['arm']==a]) for a in ARMS}
    for key,group in [('model',MODELS),('lang',LANGS)]:
        stats[key]={k:summarize([r for r in guided if r[key]==k]) for k in group}
    stats['wrong_packet']=dict(n=len(guided)*(len(records())-1),released=conflicts)
    return rows,stats

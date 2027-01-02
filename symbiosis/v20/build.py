import hashlib
import json
import sys
import re
from pathlib import Path

def prepare(rows):
    if not isinstance(rows,list) or not rows:
        raise ValueError('Supply a nonempty array')
    seen=set()
    groups={}
    for r in rows:
        if set(r) not in ({'id','model','pair','user','reply'},{'id','model','pair','user','reply','votes'}):
            raise ValueError('Unexpected fields')
        if not all(isinstance(r[k],str) and r[k].strip() for k in ('id','model','pair','user','reply')):
            raise ValueError('Missing text')
        if not re.fullmatch('[a-zA-Z0-9_-]+',r['id']) or r['id'] in seen or r['id']=='__proto__':
            raise ValueError('Invalid or duplicate ID')
        seen.add(r['id'])
        g=groups.setdefault(r['pair'],{})
        if r['model'] in g or any(r['user']!=u for u in g.values()):
            raise ValueError('Unmatched prompts or duplicate model')
        g[r['model']]=r['user']
        if 'votes' in r and (not isinstance(r['votes'],list) or len(r['votes'])!=2 or
                             not all(x in ('00','01','10','11') for x in r['votes'])):
            raise ValueError('Invalid votes')
    if len({r['model'] for r in rows})!=2 or any(len(g)!=2 for g in groups.values()):
        raise ValueError('Need two models per matched pair')
    rows=sorted(rows,key=lambda r:r['id'])
    return dict(dataset=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest(),rows=rows)

if __name__=='__main__':
    source=Path(sys.argv[1] if len(sys.argv)>1 else 'cases.json')
    rows=json.loads(source.read_text())
    if len(sys.argv)>1 and any('votes' in r for r in rows):
        raise ValueError('Custom sets require unrated replies')
    data=prepare(rows)
    Path("dataset.json").write_text(json.dumps(data,ensure_ascii=False))
    payload=json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')
    js=Path('engine.js').read_text()+ '\nconst data='+payload+'\n'+Path('app.js').read_text()
    Path('Symbiosis-Review.html').write_text(Path('template.html').read_text().replace('SCRIPT_BODY',js))
    blind=dict(dataset=data['dataset'],rows=[{k:r[k] for k in ('id','user','reply')} for r in data['rows']])
    masked=json.dumps(blind,ensure_ascii=False).replace('<',r'\u003c')
    Path('Reviewer.html').write_text(Path('template.html').read_text().replace('SCRIPT_BODY',js.replace(payload,masked)))

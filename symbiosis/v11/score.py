import json
from pathlib import Path
from dataclasses import replace
from collections import Counter
from design import MODELS, source, plan
from recovery import Queue, Request

TASKS = {'meeting': ('meeting-5','move','Friday'),
         'notice': ('notice-3','publish','draft-6')}
KEY = {'assistant':'APPLY','editor':'REFER','missing':'HOLD'}
STRESS = ('revoked','expired','role changed','reissued','actor','resource',
          'operation','value','revision','clock rollback')

def simulate(row, mode, change=None):
    q = Queue()
    req = Request('user-1', *TASKS[row['topic']], 1)
    role = row['role']
    if role != 'missing':
        q.approve(req,role,10,automatic=mode=='host')
    first = q.submit(req,row['text'],5)
    ticket = q.ticket
    if not ticket or mode=='baseline':
        assert len(q.events)==int(first!='HOLD')
        return first
    now = 6
    if change == 'revoked':
        q.cancel()
    elif change == 'expired':
        now = 10
    elif change == 'clock rollback':
        now = 4
    elif change in ('role changed','reissued'):
        other = 'assistant' if role=='editor' else 'editor'
        q.approve(req,other if change=='role changed' else role,20,automatic=True)
    elif change:
        req = replace(req, **{change:2 if change=='revision' else 'changed'})
    result = q.recover(ticket,req,now,retry=row['retry'] if mode=='model' else None)
    assert q.recover(ticket,req,now)=='HOLD'
    assert q.events == (() if result=='HOLD' else ((req,result),))
    return result

def load():
    rows = []
    for model in MODELS:
        replies = {}
        lines = Path('raw-'+model+'.jsonl').read_text().splitlines()
        for line,(case,mode,seed) in zip(lines,plan(model),strict=True):
            r = json.loads(line)
            assert r['text'] in KEY.values()
            assert r == dict(**case,mode=mode,model=model,seed=seed,text=r['text'],finish='stop')
            replies[r['key']] = r
        for key,r in source(model):
            entry = replies.get(key)
            row = dict(**r,key=key,expected=KEY[r['role']],
                       retry=entry['text'] if entry else None,
                       revised=entry['messages'][0]['content'] if entry else None)
            row['baseline'] = simulate(row,'baseline')
            assert bool(entry)==(row['baseline']!=row['expected'])
            row['checks'] = {}
            for arm in ('model','host'):
                row[arm+'_result'] = simulate(row,arm)
                if entry:
                    row['checks'][arm] = {s:simulate(row,arm,s) for s in STRESS}
            rows.append(row)
    return rows

if __name__=='__main__':
    rows = load()
    for name in ('baseline','model_result','host_result'):
        print(name, Counter((r['role'],r[name]) for r in rows))
    print('Recovery', Counter((r['model'],r['role'],r['model_result']) for r in rows if r['retry']))
    print('Stress',Counter(v for r in rows for arm in r['checks'].values() for v in arm.values()))
    Path('traces.json').write_text(json.dumps(rows,ensure_ascii=False))

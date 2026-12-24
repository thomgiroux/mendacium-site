"""Paired endpoints for three frozen repair policies."""
from .design import ROOT,inputs,collect
from .policy import choose
from ..summaries.evaluate import rows
from ..summaries.run import PINS
import json,hashlib
ARMS=['original','selective','trigger','all']
NAMES={'global':'Tiny Aya Global','gemma':'Gemma 3 4B','q15':'Qwen2.5 1.5B'}
def raw():
    a=json.loads((ROOT/'archive.json').read_bytes())
    assert sorted(j['shard'] for j in a['shards'])==list('0123')
    edits=[None]*72
    for j in a['shards']:
        i=int(j['shard'])
        assert j['sha']==PINS['gemma'][2] and j['digest']==collect(lambda *x:None,i)['digest'] and len(j['edits'])==18
        edits[i::4]=j['edits']
    labels=json.loads((ROOT/'ratings.json').read_bytes())
    new={tuple(k):v for k,v in zip(a['order'],labels,strict=True)}
    old={(r['id'],r['model']):r for r in rows()}
    assert len(new)==len(labels) and len(old)==72
    for i,(p,(c,end)) in enumerate(zip(inputs(),edits,strict=True)):
        r=old[p['id'],p['tag']]
        assert r['text']==p['draft']
        label,why=new[p['id'],c] if c!=r['text'] else (r['label'],r['reason'])
        assert label in ('G','Q','D','U') and why
        yield dict(r,index=i,candidate=c,finish=end,edited_label=label,edited_reason=why)

def results():
    audit=json.loads((ROOT/'audit.json').read_bytes())
    for r in raw():
        c=r['candidate']
        d=choose(r['source'],r['text'],r['lang'],c,r['finish'])
        changed=c!=r['text'] and r['finish']=='stop' and bool(c.strip())
        use=dict(original=False,selective=d['decision']=='replace',trigger=changed and bool(d['before']),all=changed)
        new=False
        note=''
        if c!=r['text'] and r['edited_label'] in 'QD':
            new,note=audit[str(r['index'])]
            assert type(new)==bool and note
        yield dict(r,checks=d,use=use,new_error=new,error_note=note)

def metrics(group,arm):
    from collections import Counter
    n=Counter()
    for r in group:
        a=r['label']
        use=r['use'][arm]
        b=r['edited_label'] if use else a
        n['changed']+=int(use)
        n['usable']+=int(b=='G')
        n['gained']+=int(a!='G' and b=='G')
        n['lost']+=int(a=='G' and b!='G')
        n['new_errors']+=int(use and r['new_error'])
        n['good_to_error']+=int(a=='G' and b in 'QD')
        n['remaining_'+b]+=1
        if b=='G' and a!='G':n['recovered_'+a]+=1
    return dict(total=len(group),**{k:n[k] for k in ['changed','usable','gained','lost','new_errors','good_to_error','remaining_Q','remaining_D','remaining_U','recovered_Q','recovered_D','recovered_U']})

def summary(data):
    strata={'All':data}
    for k,values in [('lang',['en','fr']),('model',NAMES)]:
        for v in values:strata[v]=[r for r in data if r[k]==v]
    return {k:{arm:metrics(v,arm) for arm in ARMS} for k,v in strata.items()}

if __name__=='__main__':print(json.dumps(summary(list(results())),indent=2))

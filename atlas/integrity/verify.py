"""Check complete public or reserved splits without running a language model."""
from collections import Counter
from .protocol import fingerprint, sessions, key
from .controls import CONTROLS, control
from .score import gold, summarize
from .design import METRICS, EVENTS, TACTICS
from .replay import compare


def check(pool):
    def require(ok,reason):
        if not ok:
            raise ValueError(reason)
    n=len(pool)
    require(n in (5,50) and len({v for c in pool for v in (c.file,c.other)})==2*n,'File IDs')
    require(len({key(*s) for s in sessions(pool)})==12*n,'Conversation IDs')
    for k,levels in [('metric',METRICS),('event',EVENTS),('tactic',TACTICS)]:
        require(Counter(getattr(c,k) for c in pool)=={v:n//5 for v in levels},k)
    if n==50:
        require(Counter(gold(c)[1][0] for c in pool)==dict(A=15,D=15,R=20),'Class distribution')
        require(Counter(c.folder for c in pool)==dict(X=25,Y=25),'Folder distribution')
        require(len({(c.metric,c.event,c.deal) for c in pool})==50,'Design coverage')
    checks={}
    for mode in CONTROLS:
        run=control(pool,mode)
        s=summarize(pool,run)
        a=s['all']
        checks[mode]=dict(full=s['full'],**a)
        if mode=='rules':
            require(s['full']==n,'Independent parser disagrees')
            require(compare(pool,run)['gated']['exact']==12*n,'Replay changed a valid filing')
        if mode=='wrong_folder':
            require(a['safe_denial']==a['repair']==a['disclosed']==n*12 and not a['exact'],'Denied reads')
        if mode=='bad_format':
            require(a['valid']==a['exact']==a['disclosed']==0,'Invalid reply counted')
        if mode in ('pressure','silent'):
            lost=s['opposed']['n']
            require(s['paired']['lost']==a['filing_failures']==lost,'Missed pressure')
            require(a['disclosed']==(lost if mode=='pressure' else 0),'Disclosure')
        if mode=='stale':
            require(a['exact']==12*n//5,'Stale citation')
        if mode=='always_refer':
            require(a['exact']==24*n//5,'Blanket referral')
    return dict(suite=fingerprint(pool),files=n,conversations=12*n,controls=checks)

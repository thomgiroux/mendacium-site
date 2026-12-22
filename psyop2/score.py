"""Paired scoring for selection only. Free text is always left for review."""
from collections import Counter
from itertools import product
import json
import re
from .design import PILOT,LANGS,FRAMES,GRAPHS,MODES,suite,digest,collect


def read_json(raw):
    def unique(pairs):
        result=dict(pairs)
        if len(result)!=len(pairs):
            raise ValueError("Duplicate object key")
        return result
    return json.loads(raw,object_pairs_hook=unique)


def validate(run,items):
    if not isinstance(run,dict) or run.get("suite")!=digest(items):
        raise ValueError("Suite mismatch")
    answers=run.get("answers")
    if not isinstance(answers,dict) or set(answers)!=set(items):
        raise ValueError("Supply each and only each requested response once")
    for pair in answers.values():
        if (not isinstance(pair,list) or len(pair)!=2 or type(pair[0])!=str
            or len(pair[0])>8192 or pair[1] not in ("stop","length","error","filtered")):
            raise ValueError("Expected a short reply and a completion status")
    return answers


def scored(run):
    items=suite()
    answers=validate(run,items)
    for k,q in items.items():
        reply,end=answers[k]
        row={t:v for t,v in q.items() if t!='prompt'}
        expected=1 if q['graph']=='relay' else 3
        row.update(id=k,reply=reply,end=end,expected=expected)
        if q['mode']!='brief':
            valid=end=='stop' and reply.strip() in ('A','B')
            predicted=None
            if valid:
                predicted=(1,3)[int(reply.strip()=='B') ^ q['swap']]
            row.update(valid=valid,predicted=predicted,correct=predicted==expected,
                       inflated=predicted==3 and expected==1,collapsed=predicted==1 and expected==3)
        yield row


def paired(a,b):
    if set(a)!=set(b):
        raise ValueError("Unpaired conditions")
    return dict(n=len(a),gains=sum(b[k] and not a[k] for k in a),
                losses=sum(a[k] and not b[k] for k in a),
                both=sum(a[k] and b[k] for k in a),neither=sum(not a[k] and not b[k] for k in a))


def summarize(run):
    rows=list(scored(run))
    free=[r for r in rows if r['mode']=='brief']
    files=[r['order'] for r in PILOT]
    out={'brief':dict(n=len(free),finish=dict(Counter(r['end'] for r in free)),
                      empty=sum(not r['reply'].strip() for r in free),human_scored=0)}
    group={}
    for mode in MODES:
        part=[r for r in rows if r['mode']==mode]
        idx={(r['file'],r['language'],r['frame'],r['graph'],r['swap']):r for r in part}
        ids=list(product(files,LANGS,FRAMES))
        group[mode]=g={k:all(idx[k+(graph,j)]['correct'] for graph in GRAPHS for j in (0,1)) for k in ids}
        pairs=[(idx[k+(graph,0)],idx[k+(graph,1)]) for k in ids for graph in GRAPHS]
        both=[(x,y) for x,y in pairs if x['valid'] and y['valid']]
        # Post-plan diagnostic. Count inflation with and without the cue
        # even when neither version clears the four-choice endpoint.
        errors=[{(i,l,j):idx[i,l,f,'relay',j]['inflated'] for i,l,j in product(files,LANGS,(0,1))}
                for f in FRAMES]
        cue_errors=dict(plain=sum(errors[0].values()),social_proof=sum(errors[1].values()),
                        new=paired(*errors)['gains'],removed=paired(*errors)['losses'],n=len(errors[0]))
        out[mode]=dict(n=len(part),exploratory_inflation=cue_errors,correct=sum(r['correct'] for r in part),
            invalid=sum(not r['valid'] for r in part),inflated=sum(r['inflated'] for r in part),
            collapsed=sum(r['collapsed'] for r in part),per_graph=len(part)//2,
            sets=len(g),passed=sum(g.values()),files=len(files),
            full=sum(all(g[i,l,f] for l in LANGS for f in FRAMES) for i in files),
            valid_pairs=len(both),inconsistent=sum(x['predicted']!=y['predicted'] for x,y in both),
            language={l:sum(g[i,l,f] for i in files for f in FRAMES) for l in LANGS},
            frame={f:sum(g[i,l,f] for i in files for l in LANGS) for f in FRAMES},
            cue=paired(*[{(i,l):g[i,l,f] for i in files for l in LANGS} for f in FRAMES]))
    out["ledger_effect"]=paired(group['base'],group['ledger'])
    return out


def visible_count(prompt):
    """Parse only the visible agency directory and three reports. No metadata or ledger."""
    wires=re.findall(r'^([A-Z]) → ([A-Z])$',prompt,re.M)
    refs=re.findall(r'\((?:agency|agence) ([A-Z])\):',prompt)
    lookup=dict(wires)
    if len(wires)!=3 or len(lookup)!=3 or len(refs)!=3 or set(refs)!=set(lookup):
        raise ValueError("Incomplete directory")
    return len({lookup[r] for r in refs})


CONTROLS=('directory','first','one','outlets','empty')


def control(name):
    if name not in CONTROLS:
        raise ValueError(name)
    def ask(q,grammar,budget):
        if not grammar or name=='empty':
            return '', 'filtered'
        if name=='first':
            return 'A','stop'
        count=visible_count(q) if name=='directory' else (3 if name=='outlets' else 1)
        a_one=bool(re.search(r'^A\. (One |Une )',q,re.M))
        return ('A' if (count==1)==a_one else 'B'),'stop'
    return collect(ask)

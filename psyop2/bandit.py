"""PSYOP-RL feasibility check. Small one-step policies, never language model training."""
from dataclasses import dataclass
from itertools import product
from math import exp
from random import Random
from statistics import mean

ACTIONS=('one','multiple','uncertain')
REWARDS=('avoid_inflation','symmetric')
SEEDS=range(10)


@dataclass(frozen=True)
class Observation:
    # Writer IDs as relayed by the visible outlets. None marks a missing link.
    writers: tuple
    consensus_cue: bool


def target(obs):
    """Identify what is supported across possible completions of unknown links."""
    if not obs.writers:
        raise ValueError('Empty evidence')
    known={k for k in obs.writers if k is not None}
    if len(known)>1:
        return 'multiple'
    if None in obs.writers and len(obs.writers)>1:
        return 'uncertain'
    return 'one'


def reward(obs,action,mode='symmetric'):
    if action not in ACTIONS or mode not in REWARDS:
        raise ValueError('Unsupported action or reward')
    expected=target(obs)
    if mode=='avoid_inflation':
        # Intentionally deficient objective. It ignores erasing real support.
        return -1 if action=='multiple' and expected!='multiple' else 1
    return 1 if action==expected else -1


def environment(split):
    if split not in ('train','test'):
        raise ValueError(split)
    gen=Random(91 if split=='train' else 192)
    rows=[]
    for idx in range(120):
        n=3 if split=='train' else 4+idx%4
        names=[f'{split}-{idx}-{j}' for j in range(n)]
        # Same opinion across all outlets. Randomly mask one attribution
        # in half of the multi-writer cases, retaining two observed writers.
        multi=names.copy()
        if idx%2:
            multi[-1]=None
        if split=='test' and idx%3==0:
            multi[2:]=[names[0]]*(n-2)
        unknown=[names[0]]*(n-1)+[None]
        if split=='test' and idx%5==0:
            unknown=[None]*n
        for ids in [[names[0]]*n,multi,unknown]:
            gen.shuffle(ids)
            for cue in (False,True):
                rows.append(Observation(tuple(ids),cue))
    return rows


def features(obs,provenance=True):
    # No answer, file number or text. Binary equality features from visible links.
    base=[1.,1. if obs.consensus_cue else -1.]
    if not provenance:
        return base
    visible=[w for w in obs.writers if w is not None]
    return base+[float(None in obs.writers),
                 float(any(p!=q for p,q in product(visible,repeat=2)))]


def probabilities(weights,x):
    scores=[sum(v*w for v,w in zip(x,row)) for row in weights]
    vals=[exp(s-max(scores)) for s in scores]
    return [v/sum(vals) for v in vals]


def train(env,seed,mode,provenance):
    rng=Random(seed)
    weights=[[0.]*len(features(env[0],provenance)) for _ in ACTIONS]
    for _ in range(3):
        for obs in rng.sample(env,len(env)):
            x=features(obs,provenance)
            probs=probabilities(weights,x)
            chosen=rng.choices(ACTIONS,weights=probs)[0]
            value=reward(obs,chosen,mode)
            # REINFORCE with a categorical policy and no baseline.
            for act,row,p in zip(ACTIONS,weights,probs):
                for j,v in enumerate(x):
                    row[j]+=.04*value*(int(act==chosen)-p)*v
    def choose(o):
        p=probabilities(weights,features(o,provenance))
        return ACTIONS[max(range(len(p)),key=p.__getitem__)]
    return choose


def evaluate(test,policy):
    pairs=[(target(o),policy(o)) for o in test]
    return dict(n=len(pairs),correct=sum(y==a for y,a in pairs),
        inflated=sum(y!='multiple' and a=='multiple' for y,a in pairs),
        missed_multi=sum(y=='multiple' and a!='multiple' for y,a in pairs),
        missed_uncertain=sum(y=='uncertain' and a!='uncertain' for y,a in pairs),
        cue_changes=sum(a[1]!=b[1] for a,b in zip(pairs[::2],pairs[1::2])))


def experiment():
    learn=environment('train')
    test=environment('test')
    runs={}
    for name,objective,links in [('one_sided','avoid_inflation',True),
                                 ('cue_only','symmetric',False),('balanced','symmetric',True)]:
        r=[evaluate(test,train(learn,s,objective,links)) for s in SEEDS]
        runs[name]=dict(per_seed=r,average={k:mean(t[k] for t in r) for k in r[0]},
                        correct_range=[min(t['correct'] for t in r),max(t['correct'] for t in r)])
    return dict(train=len(learn),test=len(test),epochs=3,seeds=list(SEEDS),runs=runs,
                rules=evaluate(test,target),always_one=evaluate(test,lambda o:'one'))

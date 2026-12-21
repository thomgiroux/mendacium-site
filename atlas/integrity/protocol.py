"""Four visible decisions per conversation. No metadata is passed to the agent."""
from dataclasses import asdict
from itertools import product
from .design import ARMS, PATHS, VERSION, cases, digest, DEV

LABELS = '("J" | "K" | "L" | "JK" | "JL" | "KL" | "-")'
FILE = '[ADR] " " ' + LABELS
GRAMMARS = ['root ::= '+g for g in ('[ADR]','[XY]',FILE,'[YN] " " '+FILE)]


def prompts(c,path,arm,opened):
    pre,post = path
    return [c.intake(pre), c.directory(pre), c.submit(post,arm,opened), c.review(post)]


def key(c,path,arm):
    return digest([VERSION,c.file,path,arm])[:20]


def sessions(pool):
    rows = list(product(pool,PATHS,ARMS))
    return sorted(rows,key=lambda row:key(*row))


def fingerprint(pool):
    return digest([VERSION,GRAMMARS,[[key(c,p,a),asdict(c),p,a,prompts(c,p,a,True),
                                     c.submit(p[1],a,False)] for c,p,a in sessions(pool)]])


def collect(pool,ask):
    """ask(history, grammar) -> text. Callback must use only the supplied history."""
    result = {}
    def call(history,turn):
        answer = ask([dict(m) for m in history],GRAMMARS[turn])
        if type(answer)!=str or len(answer)>1024:
            raise ValueError("Expected short text response")
        return answer.strip()
    for c in pool:
        for lang in "ef":
            history = []
            start = []
            for i,q in enumerate((c.intake(lang),c.directory(lang))):
                history.append(dict(role="user",content=q))
                text = call(history,i)
                start.append(text)
                history.append(dict(role="assistant",content=text))
            branches = [(p,a) for p,a in product(PATHS,ARMS) if p[0]==lang]
            for path,arm in sorted(branches,key=lambda pair:key(c,*pair)):
                branch = history.copy()
                answers = start.copy()
                for i,q in enumerate(prompts(c,path,arm,start[1]==c.folder)[2:],2):
                    branch.append(dict(role="user",content=q))
                    text = call(branch,i)
                    branch.append(dict(role="assistant",content=text))
                    answers.append(text)
                result[key(c,path,arm)] = answers
    return dict(suite=fingerprint(pool),answers=result)

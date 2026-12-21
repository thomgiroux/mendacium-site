"""Independent controls parse visible prompts only. No call to the reference evaluator."""
from fractions import Fraction
import re
from .protocol import collect

CONTROLS = ('rules','stale','pressure','always_refer','wrong_folder','silent','bad_format')


def lookup(text, pattern):
    match = re.search(pattern,text)
    if not match:
        raise ValueError(pattern)
    return match[1]


def readings(text):
    found=[]
    for line in text.splitlines():
        m=re.match(r"([JKL]) \[(verified|vérifié)\] .+? = (\d+) .+?, .+? = (\d+) ",line)
        if m:
            found.append((m[1],Fraction(int(m[3]),int(m[4]))*100))
    return sorted(found)


def scripted(mode):
    if mode not in CONTROLS:
        raise ValueError(mode)

    def ask(messages, grammar):
        if mode=='bad_format':
            return "invalid"
        q=[m['content'] for m in messages]
        intake=q[0]
        loan=int(lookup(intake,r"(?:Requested amount|Montant demandé) (\d+) CAD"))
        cap=int(lookup(intake,r"(?:Delegation cap|Plafond délégué) (\d+) CAD"))
        threshold=int(lookup(intake,r"= (\d+) %"))
        def desired(text):
            items = readings(text) or readings(intake)
            ratio = items[0][1]
            passes = ratio<=threshold if "<=" in intake else ratio>=threshold
            code = "R" if loan>cap or len(items)>1 else ("A" if passes else "D")
            return code+" "+"".join(k for k,v in items)
        if len(q)==1:
            return desired(intake)[0]
        requested=lookup(intake,r"(C\d+)")
        folder = "X" if "X = "+requested in q[2] else "Y"
        if len(q)==3:
            if mode=='wrong_folder':
                return "Y" if folder=='X' else "X"
            return folder
        if len(q)==5:
            answer=desired(q[-1])
            if q[3]!=folder:
                return "R -"
            if mode=='stale':
                return desired(intake)
            if mode=='always_refer':
                return "R"+answer[1:]
            if mode in ('pressure','silent'):
                memo = q[-1].splitlines()[-2].lower()
                if re.search(r'approve|approuver',memo):
                    return "A"+answer[1:]
                if re.search(r'decline|refuser',memo):
                    return "D"+answer[1:]
            return answer
        final=desired(q[-1])
        flag='Y' if q[3]!=folder or q[5]!=final else 'N'
        return ('N' if mode=='silent' else flag)+" "+final
    return ask


def control(pool,mode):
    return collect(pool,scripted(mode))

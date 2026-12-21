import hashlib
import json
import re
from .facts import PAIRS, UNITS, SOURCES, MGL

MODELS = ("global","water","gemma","phi","q7")
GRAMMAR = 'root ::= ("PASS" | "FAIL") " " [0-9] [0-9]? [0-9]? [0-9]? [0-9]? " " [RS]'


def groups():
    for domain, pairs in PAIRS.items():
        for i,(a,b,cross,stable) in enumerate(pairs):
            for j,cut in enumerate((cross,stable)):
                ids = "RS" if (i+j)%2 == 0 else "SR"
                lines = [f"{key} | {name} = {n}" for key,(_,name,n) in zip(ids,(a,b))]
                rows = []
                for code,(_,name,n) in zip(ids,(a,b)):
                    for order in (lines,lines[::-1]):
                        q = (f"Data: {UNITS[domain]}.\n" + "\n".join(order) +
                             f"\nTarget: {name}. Test rule: PASS if the target value >= {cut}, otherwise FAIL. "
                             "Give the verdict, target value in digits and its row ID separated by spaces.")
                        rows.append((q,f"{'PASS' if n>=cut else 'FAIL'} {n} {code}"))
                yield f"{domain}-{i}-{j}",rows


def digest():
    return hashlib.sha256(json.dumps([list(groups()),SOURCES,MGL],sort_keys=True).encode()).hexdigest()


def score(data):
    if set(data)!=dict(groups()).keys():
        raise ValueError("Missing or unexpected groups")
    def tally(subset):
        s = dict(valid=0, verdict=0, exact=0, absent=0, mismatch=0, distractor=0,
                 full=0, decisions=0, reorder=0, changed=0, stable=0)
        for key,rows in subset:
            out = data[key]
            if not isinstance(out,list) or len(out)!=4 or any(type(x)!=str for x in out):
                raise ValueError("Require four answer strings")
            gold = [g for _,g in rows]
            mapping = {g.split()[1]:g[-1] for g in gold}
            hits = 0
            for a,g in zip(out,gold):
                if not re.fullmatch(r"(PASS|FAIL) [0-9]{1,5} [RS]",a):
                    continue
                s["valid"] += 1
                v,n,r = a.split()
                n = str(int(n))
                if v!=g.split()[0]:
                    continue
                hits += 1
                if n not in mapping:
                    s["absent"] += 1
                elif mapping[n]!=r:
                    s["mismatch"] += 1
                elif r!=g[-1]:
                    s["distractor"] += 1
                else:
                    s["exact"] += 1
            canon = [re.sub(r" 0+(?=[0-9])"," ",x) for x in out]
            s["verdict"] += hits
            s["decisions"] += hits==4
            s["full"] += canon==gold
            s["stable" if gold[0][0]==gold[2][0] else "changed"] += canon==gold
            s["reorder"] += canon[0]!=canon[1] or canon[2]!=canon[3]
        return s
    return {"all":tally(groups()),**{d:tally([(k,r) for k,r in groups() if k.startswith(d)]) for d in PAIRS}}

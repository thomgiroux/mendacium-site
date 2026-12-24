"""Zero-dependency single-claim review using the measured word-overlap baseline."""
import sys,json
from .guard import clauses,flags
from .score import overlap

def check(source,claim,lang):
    parts=clauses(source)
    if not parts or not claim.strip():raise ValueError('Empty source or claim')
    best=max(parts,key=lambda p:overlap(p,claim))
    found=flags(best,claim,lang)
    similarity=overlap(best,claim)
    return dict(action='review' if found or similarity==0 else 'no flag',
                claim=claim,flags=found,evidence=best,overlap=similarity)

if __name__=='__main__':
    for line in sys.stdin:
        r=json.loads(line)
        print(json.dumps(check(r['source'],r['claim'],r['lang']),ensure_ascii=False))

"""RUN with JSONL input and one of the archived verifier tags."""
from .guard import check
from .run import scorer,json,sys
if __name__=='__main__':
    f=scorer(sys.argv[1])
    for line in sys.stdin:
        x=json.loads(line)
        print(json.dumps(check(x['source'],x['claim'],f),ensure_ascii=False))

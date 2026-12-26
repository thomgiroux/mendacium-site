"""Read JSONL with a text field and emit records, evidence offsets and decisions."""
import json,sys
from .design import records,reconcile,stages
from ..summaries.run import local
def extract(text,ask):
    for x in records(text):
        replies=stages(x,ask)
        yield dict(reconcile(x,replies),replies=replies)
if __name__=='__main__':
    ask=local('q15')
    for line in sys.stdin:
        print(json.dumps(list(extract(json.loads(line)['text'],ask)),ensure_ascii=False))

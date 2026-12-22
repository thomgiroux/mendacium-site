"""Run the verified-source guard or replay the public experiment."""
import json,sys
from pathlib import Path
from ..score import read_json
from .guard import check

if len(sys.argv)==2:
    result=check(read_json(Path(sys.argv[1]).read_bytes()))
elif len(sys.argv)==1:
    from .score import evaluate
    result=evaluate()[1]
else:
    raise SystemExit('python3 -m psyop2.origin [packet.json]')
print(json.dumps(result,ensure_ascii=False,sort_keys=True))

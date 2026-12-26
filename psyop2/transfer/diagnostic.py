"""Post hoc sensitivity and earlier-panel replay. Kept out of the primary score."""
import json
from .score import results,ROOT
from .guard import check
from ..correction.score import results as prior

def diagnostics():
    d=[r for r in results() if r['state']=='flawed']
    sensitivity={}
    for drop in sorted({r['kind'] for r in d}):
        sensitivity[drop]={l:sum(r['raw']['new_error'] for r in d if r['lang']==l and r['kind']!=drop)
                           for l in ('en','fr')}
    earlier=[r for r in prior() if r['mode']=='correct']
    held=[r for r in earlier if check(r['source'],r['draft'],r['output'],r['finish'])['status']=='review']
    return dict(exclude_one_topic_per_35=sensitivity,
        earlier=dict(total=len(earlier),held=len(held),blocked_errors=sum(r['new_error'] for r in held),
                     blocked_repairs=sum(r['clean'] for r in held)))
if __name__=='__main__':print(json.dumps(diagnostics(),indent=2))

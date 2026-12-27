"""Exploratory second pass. The frozen engine stays separate for reproducibility."""
from .engine import verify
from ..reversal.detector import flag
import json,re,sys

def priority(status,keyword):
    if status=='reversal':return 'reversal candidate'
    if status=='review' and keyword:return 'priority review'
    if status=='same tested direction':return 'direction only'
    return 'review'

def check(case,source,summary):
    result=verify(case,source,summary)
    # A necessary condition does not alone activate the default.
    rule=result['summary_rule']
    if rule['guard']=='E' and rule['effect']=='required' and re.search(
            r'\b(?:only|seulement|uniquement)\s+'+re.escape(rule['cue'])+r'\b',summary,re.I):
        rule['guard']='only E'
        result['scenarios'][1]['summary']='unresolved'
    keyword=flag(case,summary)=='check reversal'
    result['priority']=priority(result['status'],keyword)
    result['legacy_flag']=keyword
    return result

if __name__=='__main__':
    for line in sys.stdin:
        try:
            x=json.loads(line)
            result=check(x['case'],x['source'],x['summary'])
        except (ValueError,KeyError,TypeError):result={'priority':'review'}
        print(json.dumps(result,ensure_ascii=False))

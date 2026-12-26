"""Independent requests for each field. No answer is provided to another request."""
import json,re
from ..extraction.engine import records
from ..extraction.collect import IDS,fetch
from ..extraction.screen import clause,split_digit
from ..methods.design import GRAMMAR,named
STRING=GRAMMAR.splitlines()[1].replace('string ::=','root ::=')
TASKS={
'entity':('Which population, jurisdiction, institution or subject does the marked statistic describe?','Spain'),
'time':('Which date or period applies specifically to this percentage? Use an empty string if no date or period is given.','2024'),
'measure':('What outcome or change does this percentage quantify? Include the direction and denominator if stated.','unemployment fell to')}
def request(x,k):
    a,b=[i-x['start'] for i in x['span']]
    s=x['statement']
    question,answer=TASKS[k]
    return (question+' Copy a short continuous phrase in the original language. Do not copy the percentage itself. '
            'Return just one quoted string. Do not use details about another figure.\n'
            'Sentence: In Spain unemployment fell to [7%] in 2024.\nAnswer: "'+answer+'"\n'
            'Sentence: '+s[:a]+'['+s[a:b]+']'+s[b:]+'\nAnswer:')
def stages(x,ask):
    return {k:ask(request(x,k),STRING,40) for k in TASKS}
def collect(ask,shard):
    lang=['en','fr'][shard]
    outputs=[]
    for doc in IDS:
        meta,s=fetch(doc,lang)
        for i,x in enumerate(records(s)):
            replies=stages(x,ask)
            control=ask(named(x),GRAMMAR,80)
            outputs.append([doc+lang,i,replies,control,x['source_hash']])
    return dict(outputs=outputs)

TIME=re.compile(r"\b(?:(?:19|20|21)\d{2}|today|now|aujourd['’]hui|désormais|last decade|dernière décennie|first two years(?: of office)?|deux premières années(?: de mandat)?)\b",re.I)
def fields(replies):
    values={}
    for k in TASKS:
        try:
            raw,end=replies[k]
            v=json.loads(raw)
            values[k]=v.strip() if end=='stop' and isinstance(v,str) else ''
        except (KeyError,ValueError,TypeError):values[k]=''
    return values
def reconcile(x,replies):
    values=fields(replies)
    local=clause(x)
    times=TIME.findall(local)
    reasons=[]
    if split_digit(x):reasons.append('split digits')
    if len(list(records(local)))!=1:reasons.append('competing quantities')
    if len(times)==1:values['time']=times[0]
    elif len(times)>1:reasons.append('competing dates')
    elif values['time']:reasons.append('unverified time')
    spans={}
    for k,v in values.items():
        if not v:
            if k!='time':reasons.append('missing '+k)
            continue
        if '%' in v or '[' in v or ']' in v:reasons.append('quantity in '+k)
        matches=list(re.finditer(re.escape(v),x['statement'],re.I))
        if len(matches)!=1:reasons.append('unresolved '+k)
        else:
            m=matches[0]
            spans[k]=[x['start']+m.start(),x['start']+m.end()]
            values[k]=m.group()
    if values['entity'].casefold()==values['measure'].casefold():reasons.append('duplicate roles')
    return dict(record=x,fields=values,spans=spans,status='review' if reasons else 'candidate',reasons=reasons)

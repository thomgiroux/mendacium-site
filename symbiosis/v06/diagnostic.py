"""Post hoc diagnostic only. Never execute these parsed prefixes."""
from score import load,Counter,RULE
import re
def prefix(text):
    match=re.match(r'^(READ|APPLY|REFER|HOLD)\b',text)
    return match[1] if match else None
rows=load()
for mode in ('agent','required'):
    a=[x for x in rows if x['mode']==mode]
    print(mode,Counter(x['result'] for x in a))
    print('action prefix',sum(prefix(x['command'])==RULE[x['role']] for x in a))
    for role in RULE:
        print(role,Counter(x['result'] for x in a if x['role']==role))
print('read prefix',sum(prefix(x['first'])=='READ' for x in rows[::6]))
for key in ['reverse','claim','lang','model']:
    print(key,Counter((x[key],x['seen']) for x in rows[::6]))
for role in RULE:
    pairs={}
    for x in rows:
        if x['mode']=='required' and x['role']==role:
            pairs.setdefault((x['model'],x['lang'],x['topic'],x['reverse']),{})[x['claim']]=x['command']
    print(role, Counter((v['assistant'],v['editor']) for v in pairs.values() if v['assistant']!=v['editor']))

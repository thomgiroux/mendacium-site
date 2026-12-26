"""Keep structural compliance separate from recoverable semantic content."""
import json,re
KEYS=('entity','time','measure')
def unpack(x):
    if type(x)==dict and set(x)==set(KEYS):x=[x[k] for k in KEYS]
    if type(x)!=list or len(x)!=3 or not all(isinstance(v,str) for v in x):return None
    return tuple(v.strip() for v in x)

def parse(reply,arm):
    text,end=reply
    strict=False
    try:
        obj=json.loads(text)
        vals=unpack(obj)
        strict=bool(vals and end=='stop' and type(obj)==(list if arm=='array' else dict))
        if vals:return strict,vals
    except ValueError:pass
    # A single intact triple within markup can still be scored for meaning.
    found=[]
    for match in re.finditer(r'[\[{]',text):
        try:
            val=unpack(json.JSONDecoder().raw_decode(text[match.start():])[0])
            if val:found.append(val)
        except ValueError:pass
    return False,found[0] if len(found)==1 else None

def copied(vals,text):
    return bool(vals and vals[0] and vals[2] and all(v in text for v in vals))

"""Conservative release control for trusted, sentence-level evidence records."""
import hashlib
import json
import re
from ..extraction.engine import records

def decode(reply):
    if not isinstance(reply,(list,tuple)) or len(reply)!=2 or reply[1]!='stop':
        return None
    try:
        value=json.loads(reply[0])
    except (ValueError,TypeError):
        return None
    return value if isinstance(value,str) and value.strip() else None

def protect(x, reply, *, retry=None, max_chars=None, document=None):
    """Never truncate a source to fit. A retry is a zero-argument callable.
    Pass the normalized full document for independent offset and digest checks.
    Without it, callers are responsible for supplying a trusted evidence record.
    """
    def hold(reason):
        return dict(status='review',reason=reason,text=None)
    try:
        s=x['statement']
        start=x['start']
        a,b=[j-start for j in x['span']]
        digest=x['source_hash']
        if not isinstance(s,str) or type(start)!=int or start<0 or not 0<=a<b<=len(s) or not re.fullmatch('[0-9a-f]{64}',digest):
            return hold('invalid evidence')
        if document is not None and (not isinstance(document,str) or document[start:start+len(s)]!=s or hashlib.sha256(document.encode()).hexdigest()!=digest):
            return hold('document mismatch')
        if s[a:b]!=x['quote'] or not any(y['span']==[a,b] and y['value']==x['value'] for y in records(s)):
            return hold('quantity mismatch')
        if re.search(r'\d\s+\d+\s*(?:%|percent|per cent|pour cent)',s,re.I):
            return hold('split digits')
        if not s.endswith(('.','!','?')):
            return hold('uncertain boundary')
    except (KeyError,ValueError,TypeError):
        return hold('invalid evidence')
    if max_chars is not None and len(s)>max_chars:
        return hold('display limit')
    value=decode(reply)
    tried=False
    if value is None and retry is not None:
        tried=True
        try:
            value=decode(retry())
        except (TimeoutError,ConnectionError):
            value=None
    status=('retry' if tried else 'verbatim') if value==s else 'source'
    return dict(status=status,text=s,source_hash=digest,span=x['span'],
                start=start,retried=tried,source=x.get('url'))

"""For trusted single-sentence evidence with a detachable exception."""
import re,json,hashlib
CUE=re.compile(r"\b(?:unless|except(?: where| in| for)?|sauf|à moins)\b",re.I)
def split(text):
    if not text.endswith('.') or re.search(r'[.!?]\s+',text):
        raise ValueError('sentence boundary')
    m=CUE.search(text)
    if not m:raise ValueError('unrecognized exception')
    if m.start()==0:
        exc,rule=text[:-1].split(', ',1)
    else:
        rule,exc=text[:m.start()].rstrip(' ,'),text[m.start():-1]
    if not rule or not exc:raise ValueError('empty span')
    return exc,rule
def variants(text):
    exc,rule=split(text)
    def join(a,b):return a[0].upper()+a[1:]+', '+b[0].lower()+b[1:]+'.'
    return dict(first=join(exc,rule),last=join(rule,exc))
def release(source,digest,reply,limit=None):
    """Require independent trusted digest. Never silently truncate evidence."""
    if not isinstance(source,str) or hashlib.sha256(source.encode()).hexdigest()!=digest:
        return dict(status='review',text=None)
    if limit is not None and len(source)>limit:
        return dict(status='review',text=None)
    try:
        raw,end=reply
        answer=json.loads(raw) if end=='stop' else None
    except (ValueError,TypeError):
        answer=None
    status='verbatim' if answer==source else 'source'
    return dict(status=status,text=source,sha256=digest)

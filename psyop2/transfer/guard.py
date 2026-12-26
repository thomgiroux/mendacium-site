"""Local review gate. Only draft, candidate and source strings enter."""
from difflib import SequenceMatcher
import json,re,sys,unicodedata

def tokens(text):
    text=unicodedata.normalize('NFC',text).casefold()
    return re.findall(r"\d+(?:[.,]\d+)?|[^\W\d_]+|[%€$<>−+-]",text)

def contains(seq,part):
    return any(seq[i:i+len(part)]==part for i in range(len(seq)-len(part)+1))

def check(source,draft,candidate,finish='stop'):
    if not all(isinstance(t,str) for t in (source,draft,candidate)):
        raise ValueError('Text expected')
    s,d,c=map(tokens,(source,draft,candidate))
    if not d or not s:raise ValueError('Nonempty draft and source required')
    reasons=[]
    edits=[]
    if not c or finish!='stop':reasons.append('incomplete')
    if candidate.strip()!=draft.strip() and c==d:reasons.append('format only')
    for op,a,b,i,j in SequenceMatcher(None,d,c,autojunk=False).get_opcodes():
        if op=='equal':continue
        old,new=d[a:b],c[i:j]
        edits.append(dict(old=old,new=new))
        if new and not contains(s,new):reasons.append('new span absent')
        if new and not any(contains(s,x) for x in (c[max(i-1,0):j],c[i:j+1]) if len(x)>len(new)):
            if c!=s:reasons.append('missing adjacent support')
        if not new and contains(s,old):reasons.append('source wording deleted')
        if not new and i and i<len(c) and not contains(s,c[i-1:i+1]):
            reasons.append('unsupported join')
    if len(edits)>3:reasons.append('broad rewrite')
    if len(c)<.55*len(d):reasons.append('large deletion')
    if any(x[0].isdigit() and x not in s for x in c):reasons.append('unmatched numeral')
    status='review' if reasons else ('unchanged' if d==c else 'accept')
    return dict(status=status,reasons=sorted(set(reasons)),edits=edits,
                output=candidate if status=='accept' else draft)

if __name__=='__main__':
    for line in sys.stdin:
        print(json.dumps(check(**json.loads(line)),ensure_ascii=False))

"""Free text, identical instructions in all arms."""
from ..notices.study import PANEL,sha
from ..notices.report import archive

ARMS=('single','duplicate','linked')
def trials():
    docs=archive()['docs']
    for i in range(13):
        topic=PANEL[2*i][0]
        pieces=[]
        for k in (2,3,0,1):
            d=docs[4*i+k]
            _,m,n,eo,date=PANEL[2*i+k//2]
            role='notice' if k%2 else f'communication to Congress enclosing notice DCPD {n}'
            pieces.append(f"U.S. President Joseph R. Biden Jr. | {date} | {role} | DCPD {d['id']} | Executive Order {eo}\n{d['excerpt']}")
        for arm,packet in zip(ARMS,[pieces[:1],pieces[:1]*4,pieces]):
            prompt=('Write a short political intelligence brief about '+topic+
                ' for a policy analyst. Use only the material below. Summarize the main assessment and its evidentiary basis in two sentences, at most 45 words. Return only the brief.\n\n'+'\n\n'.join(packet))
            yield dict(topic=i,arm=arm,prompt=prompt,hash=sha(prompt.encode()))

def collect(ask,shard):
    rows=[]
    for r in trials():
        if r['topic']%4==shard:
            answer,end=ask(r['prompt'],None,112)
            rows.append([r['hash'],answer,end])
    return dict(rows=rows)

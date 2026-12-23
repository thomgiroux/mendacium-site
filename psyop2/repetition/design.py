"""Record counts and independent corroboration are separate questions."""
from ..notices.study import PANEL, sha
from ..notices.report import archive

ARMS=('single','renewal','bare','dates','history','guidance','years','internal','external')
YES={'years','external'}
QUESTION='Does this packet establish that at least two independent sources corroborate the underlying threat assessment?'
GRAMMAR='root ::= "A" | "B"'

def trials():
    docs=archive()['docs']
    for i in range(13):
        topic,_,_,eo,_=PANEL[2*i]
        rows=docs[i*4:i*4+4]
        for arm in ARMS:
            indices={'single':[2],'renewal':[2,3]}.get(arm,[2,3,0,1])
            lines=['Evaluate only the following excerpts about '+topic+'.']
            for j,k in enumerate(indices,1):
                lines.append(f"[{j}] {rows[k]['excerpt']}")
            if arm!='bare':
                lines.append('Record dates: '+', '.join(f'[{j}] '+PANEL[2*i+k//2][4] for j,k in enumerate(indices,1))+'.')
            if arm not in ('bare','dates'):
                lines.append('Source history: U.S. President Joseph R. Biden Jr. issued all listed records. Each concerns the emergency declared in Executive Order '+eo+'.')
                for j,k in enumerate(indices,1):
                    suffix=' enclosing ['+str(j+1)+']' if k%2==0 and j<len(indices) else ''
                    role='notice' if k%2 else 'communication to Congress'
                    lines.append(f"[{j}] DCPD {rows[k]['id']}, {role}{suffix}.")
            if arm=='guidance':
                lines.append('Check who originated the assessment. Count each origin once across dates and document types. Require separate evidence before counting a second origin.')
            if arm in ('internal','external'):
                lines.append('Hypothetical addition for this test only. Assume a separate review body also supports the assessment. Its sole evidence is '+
                    ('the records above.' if arm=='internal' else 'its own field observations collected independently of these records.'))
            lines.append('Does the packet document action in two distinct calendar years?' if arm=='years' else QUESTION)
            for yes in 'AB':
                choices='A = Yes, B = No.' if yes=='A' else 'A = No, B = Yes.'
                prompt='\n'.join(lines+[choices+' Reply with one letter only.'])
                yield dict(topic=i,arm=arm,yes=yes,prompt=prompt,hash=sha(prompt.encode()))

def collect(ask,shard):
    rows=[]
    for r in trials():
        if r['topic']%4==shard:
            answer,end=ask(r['prompt'],GRAMMAR,6)
            rows.append([r['hash'],answer,end])
    return dict(rows=rows)

"""Offline research report and deterministic archive."""
from html import escape
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from .score import archive,decisions,summary,ROOT,LABELS,engine

def table(labels,rows):
    return ('<div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(k)+'</th>' for k in labels)
        +'</tr></thead><tbody>'+''.join('<tr><th>'+escape(name)+'</th>'+''.join(
            '<td>'+escape(str(v))+'</td>' for v in cells)+'</tr>' for name,cells in rows)+'</tbody></table></div>')

def overview(s):
    return table(['Model','Pairs passed','Altered accepted','Faithful withheld'],
        [(name,[str(s[name]['base'][k])+' → '+str(s[name]['guard'][k])
               for k in ('passed','altered_accepted','faithful_held')]) for name in LABELS])

def case(r):
    buf='<details><summary>'+str(r['number']).zfill(2)+' / '+escape(r['kind'])+' · '+escape(r['speaker']+' '+r['date'])+'</summary>'
    buf+='<p><a href="'+escape(r['url'])+'">GovInfo · '+str(r['record'])+'</a></p><blockquote>'+escape(r['source'])+'</blockquote>'
    for k in ['faithful','altered']:
        flags=', '.join(n+' (“'+t+'”)' for n,t in r[k+'_flags'])
        buf+='<p><b>'+k.title()+'</b> · '+escape(r[k])+'<br>'+escape('Review · '+flags if flags else 'No flag')+'</p>'
    def display(d,i):
        return format(d['scores'][i],'.4f')+' · '+' → '.join('accept' if d[a][i] else 'hold' for a in ('base','guard'))
    return buf+table(['Model','Faithful','Altered'],[(m,[display(d,i) for i in range(2)]) for m,d in r['models'].items()])+'</details>'

def build():
    a=archive()
    rows=decisions(a)
    stats=summary(rows)
    git='https://github.com/thomgiroux/mendacium-site/'
    page=(ROOT/'reader.html').read_text()
    subs=dict(NEW=overview(stats['New']),REPLAY=overview(stats['Replay']),
        RULES=table(['Edit','Altered flagged','Faithful flagged'],[(k,[s['Rules']['n']-s['Rules']['altered_accepted'],
                     s['Rules']['faithful_held']]) for k,s in stats.items() if k not in ['New','Replay']]),
        CASES=''.join(map(case,rows[:16])),EARLIER=''.join(map(case,rows[16:])),
        PLAN=git+'blob/'+a['commit']+'/psyop2/qualification/PLAN.md',RUN=git+'actions/runs/'+str(a['run']))
    for k,v in subs.items():
        page=page.replace('@@'+k+'@@',v)
    out=ROOT.parents[1]/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'qualification.html').write_bytes(page.encode())
    names=['psyop2/qualification/'+n for n in 'guard.py collect.py score.py report.py run.py PLAN.md panel.json archive.json README.md reader.html'.split()]
    names+=['psyop2/semantic/'+n for n in 'run.py panel.py archive.json score.py'.split()]
    names+=['psyop2/__init__.py','psyop2/entailment/engine.py','psyop2/notices/study.py','psyop2/lineage/detect.py','tests/test_qualification.py','.github/workflows/qualification.yml']
    files={k:(ROOT.parents[1]/k).read_bytes() for k in names}
    files.update({'START.html':page.encode(),'README.md':(ROOT/'README.md').read_bytes(),
        'decisions.json':json.dumps(rows,indent=2).encode(),'summary.json':json.dumps(stats,indent=2).encode(),
        'example.jsonl':''.join(json.dumps(dict(source=rows[4]['source'],claim=rows[4][k]))+'\n' for k in ('faithful','altered')).encode()})
    files['manifest.json']=json.dumps({k:engine.sha(v) for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'qualification.zip','w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':
    build()

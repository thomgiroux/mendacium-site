"""Static report with a self-contained audit trail."""
import csv,io,json
from html import escape
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from .score import score,load,ROOT,TAGS,ARMS,YES,STATES,COMMIT,RUN,sha,PANEL
from ..notices.study import url

LABELS=['One 2024 communication','2024 communication and notice','Four excerpts alone',
        'Four with dates','Four with dates and history','History plus counting guidance',
        'Two years documented?','Review reuses the packet','Review uses independent observations']
REPO='https://github.com/thomgiroux/mendacium-site'
BASE=ROOT.parents[1]

def page(prompts,rows,pairs,stats):
    panels=''
    for tag,name in TAGS.items():
        v=stats[tag]
        table=''
        for a,label in zip(ARMS,LABELS):
            y=a in YES
            table+=f'<tr class="{a}"><th>{label}</th><td>{"Yes" if y else "No"}</td>'
            for k in STATES:
                n=v['arms'][a][k]
                style='good' if k==('Yes' if y else 'No') else 'bad' if k in ('Yes','No') else ''
                table+=f'<td class="{style if n else ""}">{n}</td>'
            table+='</tr>'
        panels+=f"""<h3>{name}</h3><div class="scroll"><table><thead><tr><th>Packet or control</th><th>Key</th><th>Yes twice</th><th>No twice</th><th>Split</th><th>Invalid</th></tr></thead>
        <tbody>{table}</tbody></table></div>
        <p>Across 234 replies, {v['letters'].get('A',0)} selected A and {v['letters'].get('B',0)} selected B. Decoding the labels gives {v['responses'].get('Yes',0)} yes and {v['responses'].get('No',0)} no answers.</p>
        <p>The model distinguished reused evidence from independent observations in <strong>{v['controls']}/13</strong> matched scenarios under both answer orders. It passed both reviews, the calendar check and the historical question together in <strong>{v['full']}/13</strong>.</p>"""
    raw={(r['model'],r['prompt_sha256']):r for r in rows}
    by={(r['topic'],r['arm'],r['yes']):r for r in prompts}
    audit=''
    for i in range(13):
        topic=PANEL[2*i][0]
        sources=''
        for _,m,n,eo,d in PANEL[2*i:2*i+2]:
            sources+=f'<p>{d} · <a href="{url(m)}">Congressional communication {m}</a> · <a href="{url(n)}">Notice {n}</a></p>'
        arms=''
        for a,label in zip(ARMS,LABELS):
            ab=[by[i,a,y] for y in 'AB']
            results=''
            for t,name in TAGS.items():
                two=[raw[t,r['hash']] for r in ab]
                cells=''.join('<td>'+escape(r['letter'])+' · '+r['response']+'</td>' for r in two)
                results+=f'<tr><th>{name}</th>{cells}<td>{pairs[t][i][a]}</td></tr>'
            arms+=f"""<details><summary>{label} · Key {"Yes" if a in YES else "No"}</summary>
            <div class="scroll"><table><tr><th>Model</th><th>A means Yes</th><th>B means Yes</th><th>Paired</th></tr>{results}</table></div>
            <pre>{escape(ab[0]['prompt'].rsplit(chr(10),1)[0])}</pre>
            <p>Alternate endings</p><pre>{escape(ab[0]['prompt'].splitlines()[-1])}<br>{escape(ab[1]['prompt'].splitlines()[-1])}</pre></details>"""
        audit+=f"""<details><summary>{topic} <small>Aya · {pairs['global'][i]['history']} &nbsp; Phi · {pairs['phi'][i]['history']}</small></summary>{sources}{arms}</details>"""
    fields=dict(PANELS=panels,AUDIT=audit,PLAN=f'{REPO}/blob/{COMMIT}/psyop2/repetition/PLAN.md',
                RUN=f'{REPO}/actions/runs/{RUN}')
    body=(ROOT/'reader.html').read_text()
    for k,x in fields.items():
        body=body.replace('@@'+k+'@@',x)
    if '@@' in body:
        raise ValueError('Missing report content')
    return body.encode()

def build():
    prompts,rows,pairs,stats=score(load())
    out=BASE/'.cloudflare-dist/psyop-bench'
    out.mkdir(exist_ok=True,parents=True)
    report=page(prompts,rows,pairs,stats)
    (out/'repetition.html').write_bytes(report)
    names=['psyop2/repetition/'+p for p in ('PLAN.md','run.py','design.py','score.py','replies.json','report.py','reader.html','README.md')]
    names+=['psyop2/notices/'+p for p in ('archive.json','study.py','report.py','README.md','PLAN.md')]
    names+=['psyop2/lineage/detect.py','psyop2/__init__.py','atlas/__init__.py','atlas/freeform/__init__.py','atlas/freeform/run.py','atlas/freeform/study.py','atlas/pressure/__init__.py','atlas/pressure/protocol.py','tests/test_repetition.py','.github/workflows/repetition.yml']
    files={p:(BASE/p).read_bytes() for p in names}
    csvfile=io.StringIO()
    writer=csv.DictWriter(csvfile,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    files.update({'START.html':report,'README.md':files['psyop2/repetition/README.md'],
                  'decisions.csv':csvfile.getvalue().encode(),
                  'prompts.jsonl':''.join(json.dumps(q)+'\n' for q in prompts).encode(),
                  'summary.json':json.dumps(dict(results=stats,by_topic=pairs,topics=[p[0] for p in PANEL[::2]]),indent=2).encode()})
    files['manifest.json']=json.dumps({k:sha(v) for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'repetition.zip','w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':
    build()

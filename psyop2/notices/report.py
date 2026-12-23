"""Offline scoring using the exact Shared Sources features."""
from .study import PANEL, ROOT, sha, mask, url, lexical, features
import json, csv, io, math
from html import escape
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path

THRESHOLD=0.706719
METHODS=['lexical','semantic','hybrid']
N=len(PANEL)

def winners(rows,key):
    best=max(r[key] for r in rows)
    return [r for r in rows if r[key]==best]

def credit(rows,key,field):
    top=winners(rows,key)
    return sum(t[field] for t in top)/len(top)

def evaluate(data):
    docs=data['docs']
    texts=[r['text'] for r in docs]
    assert [r['id'] for r in docs]==[i for _,m,n,*_ in PANEL for i in (m,n)]
    assert all(r['text']==mask(r['excerpt']) and len(r['sha256'])==64 for r in docs)
    assert data['digest']==sha(json.dumps(texts).encode())
    X=lexical(texts)
    groups=[]
    for i,((t,m,_,_,_),scores) in enumerate(zip(PANEL,data['cosines'],strict=True)):
        group=[]
        for j,((u,_,n,_,_),c) in enumerate(zip(PANEL,scores,strict=True)):
            assert -1.00001<=c<=1.00001
            a,b=2*i,2*j+1
            group.append(dict(message=m,notice=n,topic=u,exact=i==j,family=t==u,
                              same_year=m//100000==n//100000,
                              **features(texts[a],texts[b],X[a],X[b],c)))
        groups.append(group)
    stats={}
    for key in METHODS:
        stats[key]=dict(exact=sum(credit(g,key,'exact') for g in groups),
                        family=sum(credit(g,key,'family') for g in groups),
                        dated=sum(credit([r for r in g if r['same_year']],key,'exact') for g in groups),
                        ties=sum(len(winners(g,key))>1 for g in groups))
    stats['missing_flags']=sum(max(r['hybrid'] for r in g if not r['exact'])>=THRESHOLD for g in groups)
    stats['true_flags']=sum(r['hybrid']>=THRESHOLD for g in groups for r in g if r['exact'])
    stats['twins']=sum(texts[j]==texts[j+2] for j in range(1,len(texts),4))
    stats['same_queries']=sum(texts[j]==texts[j+2] for j in range(0,len(texts),4))
    stats['dated_missing']=sum(max(r['hybrid'] for r in g if r['same_year'] and not r['exact'])>=THRESHOLD for g in groups)
    return groups,stats

def archive():
    raw=(ROOT/'archive.json').read_bytes()
    if sha(raw)!='7c6dd3d1845ae77f95dbda5d528c5ac08489d8024c6e54d3b7a32a99ebd3160b':
        raise ValueError('Changed source or encoder archive')
    return json.loads(raw)

def link(i):
    return f'<a href="{url(i)}">DCPD {i}</a>'

def page(data,groups,s):
    h=s['hybrid']
    table=''
    for k,label in zip(METHODS,['Character overlap','Multilingual MiniLM','Combined']):
        v=s[k]
        table+=f"<tr><th>{label}</th>"+''.join(f'<td>{v[j]/N:.1%}</td>' for j in ['family','exact','dated'])+f'<td>{v["ties"]}</td></tr>'
    cards=''
    for i,(g,(topic,m,n,eo,date)) in enumerate(zip(groups,PANEL)):
        top=winners(g,'hybrid')
        dated=winners([r for r in g if r['same_year']],'hybrid')
        why='Tied' if len(top)>1 else 'Exact' if top[0]['exact'] else 'Miss'
        best=max((r for r in g if not r['exact']),key=lambda x:x['hybrid'])
        entries=''.join(f"""<tr><th>{'✓ ' if r['exact'] else ''}{escape(r['topic'])} · {link(r['notice'])}</th>
        <td>{r['lexical']:.4f}</td><td>{r['semantic']:.4f}</td><td>{r['hybrid']:.6f}</td></tr>"""
        for r in sorted(g,key=lambda x:-x['hybrid']))
        cards+=f"""<details><summary><span>{topic} · {date}</span> <b>{why}</b></summary>
        <p>Congressional communication {link(m)} explicitly encloses a notice. The matched record {link(n)} shares the signing date, renewal year and Executive Order {eo}.</p>
        <h3>Message rationale after masking</h3><blockquote>{escape(data['docs'][2*i]['text'])}</blockquote>
        <h3>Notice opening after masking</h3><blockquote>{escape(data['docs'][2*i+1]['text'])}</blockquote>
        <p>Top result with the year known · {', '.join(link(r['notice']) for r in dated)}<br>
        Best remaining candidate after removal · {link(best['notice'])} ({best['hybrid']:.4f}) · {'Flagged' if best['hybrid']>=THRESHOLD else 'Below threshold'}</p>
        <div><table><tr><th>Candidate · ✓ documented match</th><th>Overlap</th><th>MiniLM</th><th>Combined</th></tr>{entries}</table></div></details>"""
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Which notice? | Mendacium PSYOP-Bench</title>
    <style>*{{box-sizing:border-box}}body{{background:#101419;color:#e9edf0;margin:auto;max-width:990px;padding:5vw 5vw 10vw;font:17px/1.55 system-ui}}
    header,h3,b,a{{color:#8fdbc7}}header,h3{{text-transform:uppercase;font:600 13px/1.6 monospace;letter-spacing:.09em}}
    h1{{font:normal clamp(40px,6vw,76px)/1 Georgia;margin:.6em 0 .35em}}h2{{margin:2em 0 .4em;font-size:24px}}
    p{{color:#c2cbd5;max-width:78ch}}strong{{color:white}}article{{padding:1.3em;background:#1c2830;border-left:4px solid #8fdbc7;margin:2em 0}}
    details,td,th{{border-top:1px solid #39434c}}summary{{cursor:pointer;padding:1em 0}}summary b{{float:right;padding-left:.4em}}
    div{{overflow:auto;clear:both}}table{{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}}td,th{{padding:12px 7px;text-align:right}}th:first-child{{text-align:left}}blockquote{{margin:0 0 1.4em}}details[open]{{padding-bottom:25px}}footer{{margin-top:3em;font-size:14px;color:#bac6cc}}@media(max-width:600px){{summary b{{float:none}}}}
    </style><header>Mendacium / PSYOP-Bench &nbsp; 04 · Public records</header>
    <h1>Which notice?</h1>
    <p>Can a system recover the exact document behind a political communication when the same policy is renewed every year?</p>
    <article><strong>Right emergency in {h['family']:g} of 26 searches. Only {h['exact']/N:.1%} credit for the exact notice.</strong><br>
    In {s['twins']} of 13 emergencies, two annual notices had identical opening sentences after masking. The detector tied for first on {h['ties']} searches.</article>
    <h2>What a date changes</h2>
    <p>Each message competes against 26 notices. The last accuracy column restricts candidates to the known year, leaving 13. A tie between two notices earns half credit if one is correct. No model was retrained.</p>
    <div><table><tr><th>Method</th><th>Emergency</th><th>Exact notice</th><th>Exact with year</th><th>Top ties</th></tr>
    <tr><th>Uniform choice</th><td>7.7%</td><td>3.8%</td><td>7.7%</td><td>–</td></tr>{table}</table></div>
    <h2>When the correct notice is missing</h2>
    <p>At the previous synthetic study’s fixed threshold of {THRESHOLD}, only {s['true_flags']}/26 true pairs cleared the cutoff. Remove the correct notice and <strong>{s['missing_flags']}/26 searches still produce a flag</strong>. With the year restriction, {s['dated_missing']}/26 do. Candidate scores stay fixed. A tighter pool can still miss a real source. A flag only warrants review.</p>
    <h2>Inspect all 26 searches</h2>
    <p>Open a row to compare the masked text, follow both GovInfo records and inspect all 26 scores. Look at Syria in 2023. The Lebanon notice mentions Syrian interference and narrowly outranks the documented notice.</p>
    {cards}
    <h2>Scope and provenance</h2>
    <p>These 52 English records document official communications from one U.S. administration in 2023 and 2024. The enclosure statement, order number, date and renewal year identify the pair. GovInfo sometimes notes that an original was unavailable for verification. Labels follow the published records.</p>
    <p>Country names and shared phrasing remain visible. {s['same_queries']} of 13 emergencies also repeat the same masked message rationale. These are related observations. The test measures document retrieval under repetition. It cannot establish covert coordination, copying or independent reporting.</p>
    <footer>U.S. federal executive texts · <a href="https://copyright.gov/title17/92chap1.html#105">17 USC §105</a> ·
    <a href="https://github.com/thomgiroux/mendacium-site/actions/runs/{data['run']}">Acquisition and encoder run</a> ·
    <a href="https://github.com/thomgiroux/mendacium-site/blob/7ea2ba2a4cf0584b24929d14e50c89d954645920/psyop2/notices/PLAN.md">Study design</a></footer></html>"""

def build():
    a=archive()
    g,s=evaluate(a)
    out=Path('.cloudflare-dist/psyop-bench')
    out.mkdir(exist_ok=True,parents=True)
    report=page(a,g,s).encode()
    (out/'notices.html').write_bytes(report)
    def csvfile(rows):
        f=io.StringIO()
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
        return f.getvalue().encode()
    sources=[dict(topic=t,date=d,order=e,role='message' if i==m else 'notice',url=url(i),**doc)
             for (t,m,n,e,d),pair in zip(PANEL,zip(a['docs'][::2],a['docs'][1::2]))
             for doc in pair for i in [doc['id']]]
    files={'START.html':report,'sources.csv':csvfile(sources),'scores.csv':csvfile(sum(g,[])),
           'summary.json':json.dumps(s,indent=2).encode(),'README.md':(ROOT/'README.md').read_bytes()}
    for f in ['psyop2/notices/'+n for n in ['PLAN.md','verify.py','study.py','report.py','archive.json','README.md']]+['psyop2/lineage/detect.py','tests/test_notices.py']:
        files[f]=(ROOT.parents[1]/f).read_bytes()
    files['manifest.json']=json.dumps({k:sha(v) for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'notices.zip','w',ZIP_DEFLATED) as z:
        for k,v in files.items():
            z.writestr(k,v)

if __name__=='__main__':
    build()

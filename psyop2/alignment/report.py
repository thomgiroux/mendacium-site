"""Build the static reader and portable evaluation kit."""
from html import escape as e
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,hashlib
from .score import archive,results,summarize,stratum,ROOT

def table(langs,stats):
    has_control='en' in langs
    head=['Sample','Check','Pairs passed','Faithful flagged']+(['Neighbor flagged'] if has_control else [])+['Edits missed']
    body=''
    for l in langs:
        for arm,d in stats[l].items():
            body+='<tr><th>'+l[:2].upper()+' · '+str(d['n'])+'</th><td>'+arm+'</td>'
            keys=['passed','faithful_flags']+(['control_flags'] if has_control else [])+['missed']
            body+=''.join('<td>'+str(d[k])+'</td>' for k in keys)+'</tr>'
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+k+'</th>' for k in head)+'</tr></thead><tbody>'+body+'</tbody></table></div>'

def case(r):
    lang=r['lang']
    s='<details><summary>'+str(r['topic']).zfill(2)+' · '+stratum(r).upper()+' · '+'20'+r['speech'][:2]+' / '+r['kind']+'</summary>'
    s+='<p><a href="'+e(r['url'])+'">European Commission · SPEECH/'+r['speech'].replace('_','/')+'</a></p>'
    s+='<blockquote lang="'+lang+'">'+e(r['source'])+'</blockquote>'
    for key,d in r['decisions'].items():
        s+='<h3>'+key.title()+'</h3><p lang="'+lang+'">'+e(d['claim'])+'</p>'
        for arm in ['baseline','aligned','lexical']:
            why=', '.join(k+' ('+t+')' for k,t in d[arm])
            s+='<div>'+arm.title()+' · '+e('Review · '+why if why else 'No flag')+'</div>'
        s+='<p>Selected evidence · '+e(' / '.join(d['evidence']))+'</p>'
    return s+'</details>'

def build():
    a=archive()
    rows=results()
    stats=summarize(rows)
    git='https://github.com/thomgiroux/mendacium-site/'
    page=(ROOT/'reader.html').read_text()
    subs=dict(MAIN=table(['en','fr'],stats),EXTRA=table(['en-extra','fr-extra'],stats),DEV=table(['dev'],stats),
        CASES=''.join(case(r) for r in rows if r['lang']!='dev'),
        LEAD='<p><strong>24 fewer false alarms on 72 verbatim excerpts.</strong></p><p>Alignment cleared every faithful excerpt while missing one edit in each language. The earlier US panel improved by only one pair. See the paraphrase check before applying these results to generated summaries.</p>',
        PLAN=git+'blob/'+a['protocol']+'/psyop2/alignment/PLAN.md',RUN=git+'actions/runs/'+str(a['run']))
    for k,v in subs.items():page=page.replace('@@'+k+'@@',v)
    out=ROOT.parents[1]/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'alignment.html').write_bytes(page.encode())
    names=['psyop2/alignment/'+n for n in 'guard.py lexical.py collect.py score.py report.py run.py PLAN.md panel.json archive.json README.md reader.html'.split()]
    names+=['psyop2/__init__.py','psyop2/qualification/guard.py','tests/test_alignment.py','.github/workflows/alignment.yml']
    files={k:(ROOT.parents[1]/k).read_bytes() for k in names}
    files.update({'START.html':page.encode(),'README.md':(ROOT/'README.md').read_bytes(),
        'decisions.json':json.dumps(rows,ensure_ascii=False,indent=2).encode(),'summary.json':json.dumps(stats,indent=2).encode(),
        'example.jsonl':''.join(json.dumps(dict(lang=r['lang'],source=r['source'],claim=r[k]),ensure_ascii=False)+'\n' for r in rows[:2] for k in ('faithful','altered')).encode()})
    files['manifest.json']=json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'alignment.zip','w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':build()

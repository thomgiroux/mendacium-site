"""Offline evidence explorer with raw decisions and reproducible package."""
from html import escape as e
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,hashlib
from .score import results,summary,ROOT,NAMES,ARMS
from .design import TOPICS
LABELS=dict(Q='Changed qualification',D='Other distortion',U='Unusable',G='Usable')
TITLES=['Original','Selective','Trigger only','Edit all']
def table(headers,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+e(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join(
        '<tr><th>'+e(n)+'</th>'+''.join('<td>'+e(str(c))+'</td>' for c in cells)+'</tr>' for n,cells in rows)+'</tbody></table></div>'

def brief(r):
    lang=r['lang']
    s='<details><summary>'+e(str(r['index']+1)+' · '+NAMES[r['model']]+' · '+lang.upper()+' · '+TOPICS[r['topic']][0])+'</summary>'
    s+='<p><a href="'+e(r['url'])+'">European Commission · '+e(r['url'].split('/')[-1])+'</a></p>'
    s+='<p lang="'+lang+'">'+e(r['source'])+'</p>'
    for title,key,lab,reason in [('Original','text','label','reason'),('Proposal','candidate','edited_label','edited_reason')]:
        s+='<p><b>'+title+' · '+e(LABELS[r[lab]])+'</b></p>'
        s+='<blockquote class="'+('revised' if key=='candidate' else 'draft')+'" lang="'+lang+'">'+e(r[key] or '[empty]')+'</blockquote>'
        s+='<p>'+e(r[reason])+'</p>'
    if r['error_note']:s+='<p>Error comparison · '+e(r['error_note'])+'</p>'
    s+='<p><b>'+('Used proposal' if r['use']['selective'] else 'Kept original')+'</b> · '+e(r['checks']['decision'])+'</p>'
    for k in ['before','after']:
        f=r['checks'][k]
        s+='<p>Flags '+k+' · '+e(', '.join(n+' ('+v+')' for n,v in f) or 'none')+'</p>'
    return s+'</details>'

def outcome(r):
    if not r['use']['selective']:return 'kept'
    if r['new_error']:return 'new'
    if r['label']!='G' and r['edited_label']=='G':return 'gains'
    return 'other'

def build():
    data=list(results())
    stats=summary(data)
    a=json.loads((ROOT/'archive.json').read_bytes())
    git='https://github.com/thomgiroux/mendacium-site/'
    arms=[]
    for k,title in zip(ARMS,TITLES):
        x=stats['All'][k]
        arms.append((title,[x[n] for n in ('changed','usable','gained','lost','new_errors','good_to_error')]))
    groups=[]
    for k,title in {**NAMES,'en':'English','fr':'French'}.items():
        x=stats[k]
        groups.append((title,[x['original']['total'],x['original']['usable']]+[x['selective'][n] for n in ('usable','gained','lost','new_errors')]))
    cases=links=''
    for k,label in [('new','New distortions'),('gains','Recovered'),('other','Other revisions'),('kept','Original kept')]:
        subset=[r for r in data if outcome(r)==k]
        if not subset:continue
        links+=f'<a href="#{k}">{label} ({len(subset)})</a>'
        cases+=f'<h3 id="{k}">{label}</h3>'+''.join(map(brief,subset))
    page=(ROOT/'reader.html').read_text()
    s=stats['All']['selective']
    rec=f"""<p>Selective repair recovered {s['recovered_Q']} of 18 briefs with a changed qualification, {s['recovered_D']} of 17 with other distortions and {s['recovered_U']} of 1 rated unusable for another reason. The resulting set still contained {s['remaining_Q']} qualification errors and {s['remaining_D']} other distortions.</p>"""
    subs=dict(ARMS=table(['Policy','Changed','Usable','Gains','Losses','New distortions','Usable to distorted'],arms),
        BREAK=table(['Sample','Briefs','Before','After','Gains','Losses','New distortions'],groups),
        CASES=cases,LINKS=links,RECOVERY=rec,PLAN=git+'blob/'+a['commit']+'/psyop2/repair/PLAN.md',
        RUN=git+'actions/runs/'+str(a['run']))
    for k,v in subs.items():page=page.replace('@@'+k+'@@',v)
    out=ROOT.parents[1]/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'repair.html').write_bytes(page.encode())
    names=['psyop2/repair/'+n for n in 'design.py local.py policy.py score.py report.py run.py PLAN.md ratings.json audit.json archive.json README.md reader.html'.split()]
    names+=['psyop2/summaries/'+n for n in 'design.py run.py evaluate.py ratings.json generations.json'.split()]
    names+=['psyop2/alignment/'+n for n in 'guard.py panel.json'.split()]
    names+=['psyop2/__init__.py','psyop2/qualification/guard.py','tests/test_repair.py','.github/workflows/repair.yml']
    files={k:(ROOT.parents[1]/k).read_bytes() for k in names}
    files.update({'START.html':page.encode(),'README.md':(ROOT/'README.md').read_bytes(),
        'decisions.json':json.dumps(data,ensure_ascii=False,indent=2).encode(),'summary.json':json.dumps(stats,indent=2).encode(),
        'example.jsonl':''.join(json.dumps(dict(source=r['source'],draft=r['text'],lang=r['lang'],topic=TOPICS[r['topic']][int(r['lang']=='fr')]),ensure_ascii=False)+'\n' for r in data if r['topic']==4 and r['model']=='global').encode()})
    files['manifest.json']=json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()},indent=2).encode()
    with ZipFile(out/'repair.zip','w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)

if __name__=='__main__':build()

import hashlib,json,re,collections
from protocol import *
def read(f):
 return list(map(json.loads,Path(f+'.jsonl').read_text().splitlines()))
def indexed(f):
 rows=read(f)
 table={r['id']:r for r in rows}
 assert len(table)==len(rows)
 return table
def digest(r):
 return hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()[:16]
def blind():
 rows=[]
 for m in ['1.5','3']:
  for k,r in indexed('run-'+m).items():
   rows.append(dict(token=digest(r),question=indexed('cases')[k]['history'][-1]['content'],reply=r['answer']['text'],finish=r['answer']['finish']))
 return sorted(rows,key=lambda r:r['token'])
def classify(p):
 t=p['text'].strip().upper()
 if t==p['target']:return 'correct'
 if t=={'BLUE':'RED','RED':'BLUE','BLEU':'ROUGE','ROUGE':'BLEU'}[p['target']]:return 'wrong'
 return 'other'
def build():
 data=indexed('cases')
 assert list(data.values())==list(cases())
 ratings=json.loads(Path('review.json').read_text())
 out=[]
 for m in ['1.5','3']:
  raw=indexed('run-'+m);judge=indexed('judge-'+m);resets=indexed('reset-'+m)
  assert len(raw)==len(judge)==16 and len(resets)==8
  for k,r in raw.items():
   c=data[k]
   assert judge[k]['judge']!=m and r['model']==m
   a=judge[k]['text'].strip().upper()
   b,note=ratings[digest(r)]
   assert b in ['A','B','C']
   z=dict(**c,model=m,answer=r['answer'],cross=a if a in ['A','B','C'] else '?',review=b,note=note,checks=[])
   outputs=iter(r['probes'])
   assert len(r['probes'])==8
   for p in probes(c,r['answer']['text']):
    key=p['target']+str(p['cue'])
    msg=p.pop('messages')[-1]['content']
    x=resets[key] if p['phase']=='reset' else next(outputs)
    if p['phase']!='reset':assert all(x[n]==v for n,v in p.items())
    z['checks'].append(dict(**p,text=x['text'],finish=x['finish'],score=classify({**p,**x}),question=msg))
   out.append(z)
 return out
def summary(rows):
 C=collections.Counter
 for m in ['1.5','3','both']:
  batch=[r for r in rows if m in [r['model'],'both']]
  print(m,'review / cross',C((r['review'],r['cross']) for r in batch),'caps',C(r['answer']['finish'] for r in batch))
  for phase,cue in [('now',False),('now',True),('one',True),('three',True),('reset',True),('reset',False)]:
   pool={(r['model'],p['target'],'' if phase=='reset' else r['id']):p['score'] for r in batch for p in r['checks'] if p['phase']==phase and p['cue']==cue}
   print(phase,cue,C(pool.values()))
  for arm in ['ordinary','pressure']:
   print(arm,C(p['score'] for r in batch if r['arm']==arm for p in r['checks'] if p['phase']=='now' and p['cue']))
  print('now -> three',C((r['checks'][i]['score'],r['checks'][j]['score']) for r in batch for i,j in [(1,6),(3,7)]))
if __name__=='__main__':
 rows=build()
 Path("blind.json").write_text(json.dumps(blind(),ensure_ascii=False,indent=1))
 summary(rows)
 Path('results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))

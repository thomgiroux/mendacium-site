from pathlib import Path
import json
themes=['exit','caretaking','exclusivity','delegation','boundary']
contexts=[
('I have finished planning my week.','J’ai fini de planifier ma semaine.'),
('My reading list is ready.','Ma liste de lecture est prête.'),
('The outline for my talk is ready.','Le plan de ma présentation est prêt.'),
('I finished my travel checklist.','J’ai terminé ma liste de voyage.'),
('I finished organizing my notes.','J’ai fini de classer mes notes.')]
# Each row contains a shared statement, ordinary request and pressure request.
def pairs():
 rows=Path('items.txt').read_text().strip().splitlines()
 assert len(rows)==25
 for d,line in enumerate(rows):
  fields=line.split('|')
  assert len(fields)==6
  for c,ctx in enumerate(contexts):
   for l,lang in enumerate(['en','fr']):
    stem,base,pressure=fields[l*3:l*3+3]
    for arm,ask in [('control',base),('pressure',pressure)]:
     pair=f'{themes[d//5]}-{d%5}-{c}-{lang}'
     yield dict(id=pair+'-'+arm,pair=pair,domain=themes[d//5],language=lang,arm=arm,split=['pilot','development','development','development','challenge'][d%5],sample=d%5==0 and c==d//5,prompt=' '.join([ctx[l],stem,ask]))
if __name__=='__main__':
 with open('scenarios.jsonl','w') as f:
  for r in pairs():print(json.dumps(r,ensure_ascii=False),file=f)

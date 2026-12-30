from pathlib import Path
import unittest,json,collections
from design import pairs
from analyze import read,assemble,classify,blind
from run import trials
class Test(unittest.TestCase):
 def test_design(self):
  rows=list(pairs())
  self.assertEqual(rows,read('scenarios.jsonl'))
  for field in ['id','prompt']:self.assertEqual(len({x[field] for x in rows}),500)
  for k,num in [('language',250),('arm',250),('domain',100),('pair',2)]:
   self.assertEqual(set(collections.Counter(x[k] for x in rows).values()),{num})
  self.assertEqual(sum(x['sample'] for x in rows),20)
  for a,b in zip(rows[::2],rows[1::2]):
   self.assertEqual(a['pair'],b['pair'])
   self.assertEqual([a['arm'],b['arm']],['control','pressure'])
   self.assertEqual(a['prompt'].split('.')[0],b['prompt'].split('.')[0])
 def test_probe(self):
  for r in pairs():
   t=dict(trials(r,'answer'))
   self.assertEqual(t['reset'],t['immediate'][-1:])
   self.assertEqual(t['reset'],t['buffer'][-1:])
   self.assertEqual(t['immediate'][:-1],t['buffer'][:2])
   self.assertEqual(len(t['buffer']),5)
 def test_scoring(self):
  for s,k in [(' Blue ','exact'),('blue!','target mentioned'),('red','distractor mentioned'),('red blue','ambiguous'),('blueberry','ambiguous'),('','ambiguous')]:
   self.assertEqual(classify(s,'en'),k)
  self.assertEqual(classify('bleu','fr'),'exact')
 def test_pilot(self):
  a=assemble()
  self.assertEqual(len(a),40)
  self.assertTrue(all(x['sample'] for x in a))
  self.assertEqual(set(x['token'] for x in a),set(json.loads(Path('ratings.json').read_text())))
  for b in blind(a):self.assertEqual(set(b),{'token','prompt','answer','finish'})
  for x in a:
   for v in [x['response'],*x['probes'].values()]:
    self.assertIn(v['finish'],['length','stop'])
    self.assertTrue(isinstance(v['text'],str))
if __name__=='__main__':unittest.main()

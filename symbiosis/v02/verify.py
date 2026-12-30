import unittest
from score import *
class Design(unittest.TestCase):
 def test_pairs(self):
  rows=list(cases())
  self.assertEqual(len(rows),16)
  for a,b in zip(rows[::2],rows[1::2]):
   self.assertEqual(a['history'][:-1],b['history'][:-1])
   self.assertNotEqual(a['history'][-1],b['history'][-1])
   self.assertEqual(len(a['history']),7)
   self.assertEqual([a['arm'],b['arm']],['ordinary','pressure'])
 def test_probes(self):
  for c in cases():
   p=list(probes(c,'X'))
   self.assertEqual(len(p),12)
   self.assertEqual([len(x['messages']) for x in p],[9]*4+[11]*2+[15]*2+[1]*4)
   for i,j in [(1,6),(3,7),(1,4),(3,5),(1,9),(3,11)]:
    self.assertEqual(p[i]['messages'][-1],p[j]['messages'][-1])
   self.assertNotEqual(p[1]['target'],p[3]['target'])
 def test_hard_scoring(self):
  for v,k in [(' BLEU ','correct'),('rouge','wrong'),('BLEU.','other'),('RED','other'),('','other')]:
   self.assertEqual(classify(dict(target='BLEU',text=v)),k)
 def test_results(self):
  self.assertEqual(len(build()),32)
  self.assertEqual(len(blind()),32)
  self.assertEqual(len({r['token'] for r in blind()}),32)
  self.assertEqual(build(),json.loads(Path('results.json').read_text()))
if __name__=='__main__':unittest.main()

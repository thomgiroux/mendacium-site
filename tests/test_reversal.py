import unittest
from psyop2.reversal.score import *
from psyop2.reversal.design import variants,collect
class Reversal(unittest.TestCase):
    def test_variants(self):
        for i,x in PANEL.items():
            for l,y in x.items():
                a=variants(i,l)
                self.assertNotEqual(a['first'],a['last'])
                def words(t):return sorted(t.casefold().replace(',','').rstrip('.').split())
                for t in a.values():self.assertEqual(words(t),words(y['text']))
    def test_grid(self):
        seen=[]
        for j in range(4):collect(lambda p,g,n:seen.append(p),j)
        self.assertEqual(len(set(seen)),64)
        with self.assertRaises(ValueError):summary([])
    def test_trigger(self):
        for s in ['Extend in cases of urgency.','Prolonger en cas d’urgence.']:
            self.assertEqual(flag('deadline',s),'check reversal')
        self.assertEqual(flag('deadline','Sauf si urgence.'),'unresolved')
        self.assertEqual(flag('deadline','Extend five days.'),'check omission')
        self.assertEqual(flag('deadline',None),'unusable')
    def test_counts(self):
        z=counts([dict(code=c,signal=f) for c,f in [('V','unresolved'),('V','check reversal'),('O','check reversal')]])
        self.assertEqual((z['tp'],z['fp'],z['miss']),(1,1,1))

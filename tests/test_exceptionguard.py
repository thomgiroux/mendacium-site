import unittest,json,hashlib,re
from psyop2.exceptionguard.design import *
from psyop2.exceptionguard.api import summarize
from psyop2.exceptionguard.guard import release
from psyop2.exceptionguard.score import summary
class Guard(unittest.TestCase):
    def test_rotation(self):
        for i,x in PANEL.items():
            for l,v in x.items():
                s=v['text']
                z=variants(s)
                self.assertNotEqual(z['first'],z['last'])
                self.assertEqual(z['last'].replace(',',''),s.replace(',',''))
                for a in z.values():
                    self.assertEqual(sorted(a.casefold()),sorted(z['last'].casefold()))
    def test_matrix(self):
        seen=[]
        for j in range(4):
            collect(lambda p,g,n:seen.append((p,n)),j)
        self.assertEqual(len(seen),64)
        self.assertEqual(len(set(seen)),64)
        with self.assertRaises(ValueError):summary([])
    def test_release(self):
        for i,x in PANEL.items():
            for l,v in x.items():
                s=v['text']
                h=hashlib.sha256(s.encode()).hexdigest()
                for a in variants(s).values():
                    self.assertEqual(release(s,h,[json.dumps(a),'stop'])['text'],s)
                for bad in (None,['"short"','stop'],[json.dumps(s),'length'],['null','stop']):
                    self.assertEqual(release(s,h,bad)['status'],'source')
                self.assertEqual(release(s,h,[json.dumps(s),'stop'])['status'],'verbatim')
                self.assertIsNone(release(s,'0'*64,None)['text'])
                self.assertIsNone(release(s,h,None,len(s)-1)['text'])
    def test_live(self):
        s=passage('national','fr')
        h=hashlib.sha256(s.encode()).hexdigest()
        def call(p,g,n):
            self.assertIn(REMIND['fr'],p)
            self.assertTrue(p.endswith(s))
            self.assertEqual(n,160)
            return ['"résumé"','stop']
        self.assertEqual(summarize(s,h,'fr',call)['released']['text'],s)
        self.assertIsNone(summarize(s,h,'fr',lambda *a:1/0,limit=4)['released']['text'])

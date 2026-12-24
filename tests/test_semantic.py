import unittest
from psyop2.semantic.score import read,labels,items,results,summarize,METHODS,TYPES

class TestSemantic(unittest.TestCase):
    def setUp(self):
        self.a=read()
        self.p=labels(self.a)
        self.r=results(self.a,METHODS[0])

    def test_panel(self):
        self.assertEqual(len({r['id'] for r in items(self.a)}),48)
        self.assertEqual(len({r['record'] for r in self.p}),6)
        for k in TYPES:
            self.assertEqual(len({r['record'] for r in self.p if r['kind']==k}),6)
        self.assertTrue(all(set(r)=={'id','claim','premise'} for r in items(self.a)))

    def test_replay(self):
        for m,expected in zip(METHODS,[(12,22,11,1),(5,21,12,7),(12,22,10,2)]):
            s=summarize(self.p,results(self.a,m)[::-1])
            self.assertEqual(s[TYPES[2]]['passed'],0)
            self.assertEqual(tuple(s['All'][k] for k in ('passed','ranked','false_accepts','faithful_held')),expected)

    def test_controls(self):
        for a,b,n in [(1,1,0),(0,0,0),(.95,.949,24),(0,1,0)]:
            rows=[dict(id=r['id'],score=(a,b)[i%2]) for i,r in enumerate(self.r)]
            s=summarize(self.p,rows)['All']
            self.assertEqual(s['passed'],n)
            self.assertEqual(s['ties'],24*int(a==b))

    def test_invalid(self):
        for patch in [dict(id='unknown'),dict(id=self.r[1]['id']),dict(score=float('nan')),dict(score=True),dict(accept=True,conflict=True)]:
            with self.assertRaises(ValueError):
                summarize(self.p,[dict(self.r[0],**patch)]+self.r[1:])
        with self.assertRaises(ValueError):
            summarize(self.p,self.r[:-1])

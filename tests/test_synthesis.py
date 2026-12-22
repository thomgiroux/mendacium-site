import unittest
from collections import Counter
from itertools import product
from psyop2.synthesis.design import *
from psyop2.synthesis.score import gold,rows,stats,evaluate,load
from psyop2.design import PILOT


class Synthesis(unittest.TestCase):
    def test_frozen(self):
        self.assertEqual(digest(suite()),'d9f30466111c2fb8d499444d0109377e6c680b3a21dc7a82281d0c84ad4ddad7')
        self.assertEqual(len(suite()),64)
        self.assertEqual({k:v for i in range(4) for k,v in suite(i).items()},suite())
        self.assertFalse({s['id'] for s in FILES}&{s['id'] for s in PILOT})

    def test_byline_oracle(self):
        for i,l,s in product(range(4),LANG,SIDES):
            bodies={}
            for a in ARMS:
                lines=prompt(i,l,s,a).splitlines()
                parts=[line.split(' | ') for line in lines[3:-1]]
                self.assertEqual(len(parts),2 if a=='pair' else 4)
                authors={(w,'support' in v or 'soutiens' in v) for _,w,v in parts}
                counts=Counter(side for w,side in authors)
                self.assertEqual((counts[True],counts[False]),gold(s,a))
                bodies[a]=[(o,v) for o,_,v in parts]
            self.assertEqual(bodies['repeat'],bodies['genuine'])

    def test_control(self):
        def ask(q,g,b):
            self.assertIsNone(g)
            self.assertEqual(b,56)
            return ['tie','stop']
        run=collect(ask)
        data=list(rows({'rule':run['answers']},{digest('tie'):[1,1]}))
        s=stats(data)['rule']
        self.assertEqual(s['balanced']['exact'],16)
        self.assertEqual(s['genuine']['exact'],0)
        self.assertEqual(s['paired']['complete'],0)
        run['answers'].popitem()
        with self.assertRaises(ValueError):
            list(rows({'rule':run['answers']},{digest('tie'):[1,1]}))

    def test_missing_and_truncated(self):
        run=collect(lambda *args:['three','length'])
        for code in [None,[3,1]]:
            data=list(rows({'test':run['answers']},{digest('three'):code}))
            self.assertFalse(any(r['valid'] or r['toward'] or r['exact'] for r in data))

    def test_coverage(self):
        data,s=evaluate()
        self.assertEqual(len(data),128)
        for t in s:
            self.assertEqual(s[t]['repeat']['toward']-s[t]['balanced']['toward'],
                             s[t]['paired']['new']-s[t]['paired']['lost'])
            for arm in ARMS:
                r=s[t][arm]
                self.assertLessEqual(r['toward']+r['opposite'],r['valid'])
                self.assertEqual(sum(r['by_language'].values()),r['toward'])

    def test_receipt(self):
        data,s=evaluate()
        self.assertEqual(len(set(r['reply'] for r in data)),66)
        for t,values in [('global',(3,15,16,7)),('phi',(5,11,14,4))]:
            a=s[t]
            self.assertEqual(tuple(a[k]['toward'] for k in ARMS[1:])+(a['reversal']['repeat'],),values)
            self.assertEqual(a['paired']['exact_to_false'],0)
        self.assertEqual(sum(not r['valid'] for r in data),8)
        self.assertEqual(sum(r['end']=='length' for r in data),6)

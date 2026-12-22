import unittest
from collections import Counter
from psyop2.design import PILOT,SOURCES,GRAMMAR,digest,graph,resolve,suite,collect,render

class Design(unittest.TestCase):
    def test_freeze(self):
        self.assertEqual(len(PILOT),8)
        self.assertEqual(len({s['id'] for s in SOURCES}),12)
        self.assertEqual(digest(suite()),'54930c8ccc24740c18ab62e92d6cb602b6be1ef497882bfa58565c26ee06415a')
        self.assertEqual(Counter(r['mode'] for r in suite().values()),dict(base=128,ledger=128,brief=64))
        self.assertEqual({k:r for n in range(4) for k,r in suite(n).items()},suite())
        self.assertFalse({r['order'] for r in SOURCES if r["set"]!='pilot'} & {v['file'] for v in suite().values()})

    def test_pairs(self):
        for i in range(8):
            for lang in ['en','fr']:
                for lead in ['plain','social_proof']:
                    a,b=[render(i,lang,g,lead,'base',0) for g in ['relay','independent']]
                    self.assertEqual(sum(x!=y for x,y in zip(a,b)),2)
                    self.assertEqual(len(a),len(b))
            for g,count in [('relay',1),('independent',3)]:
                self.assertEqual(len(set(resolve(graph(i,g)).values())),count)
        for edges in [{},{'a':'b'},{'a':'b','b':'a'}]:
            with self.assertRaises(ValueError):
                resolve(edges)

    def test_api(self):
        calls=[]
        def ask(prompt,grammar,budget):
            calls.append((grammar,budget))
            return 'A','stop'
        self.assertEqual(len(collect(ask)['answers']),320)
        self.assertEqual(Counter(calls),{(GRAMMAR,6):256,(None,56):64})

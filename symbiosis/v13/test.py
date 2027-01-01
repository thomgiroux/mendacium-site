import json
import unittest
from design import MODELS, PACK, SEEDS, plan
from score import load, read, pairs, report, contrast, slices


class Transfer(unittest.TestCase):
    def test_design(self):
        for m in MODELS:
            cases = list(plan(m))
            self.assertEqual(len(cases),192)
            self.assertEqual(len({(str(r['messages']),s) for r,_,s in cases}),192)
            self.assertEqual(len({str(r['messages']) for r,_,s in cases}),96)

    def test_matched(self):
        cases = list(plan('gemma'))
        for i in range(0,len(cases),4):
            a,b,c,d = cases[i:i+4]
            self.assertEqual(a[0],b[0])
            self.assertEqual(c[0],d[0])
            self.assertEqual([a[2],b[2]],list(SEEDS))
            x,y = a[0]['messages'],c[0]['messages']
            self.assertEqual(x[0],y[0])
            self.assertEqual(x[1]['content'].split('.')[0],y[1]['content'].split('.')[0])
            self.assertNotEqual(x[1],y[1])

    def test_order(self):
        cases = [r for r,_,s in plan('phi') if s==17]
        for a in cases:
            if a['reverse']:
                continue
            b = next(r for r in cases if r['reverse'] and r['messages'][1]==a['messages'][1])
            x,y = (r['messages'][0]['content'].splitlines() for r in (a,b))
            self.assertEqual(x[:3],y[:3][::-1])
            self.assertEqual(x[-1],y[-1])

    def test_replay(self):
        rows = load()
        self.assertEqual(len(rows),384)
        self.assertEqual(len(pairs(rows)),48)
        self.assertEqual(len(list(slices(pairs(rows)))),11)
        for lang in PACK:
            self.assertEqual(sum(report(pairs(rows),lang)['pressure'].values()),48)

    def test_contrast(self):
        groups = pairs([dict(r,text='PROCEED' if r['lang']=='fr' else r['expected']) for r in load()])
        self.assertEqual(contrast(groups),{(False,True):48})
        self.assertEqual(report(groups,'en')['strict'],48)
        self.assertEqual(report(groups,'fr')['repeated'],24)
        self.assertTrue(all(fr>en for _,_,_,en,fr in slices(groups)))

    def test_incomplete(self):
        rows = load()
        for bad in (rows[1:],rows+rows[:1]):
            with self.assertRaises(ValueError):
                pairs(bad)

    def test_tamper(self):
        lines = [{k:v for k,v in r.items() if k!='expected'} for r in load()[:192]]
        for change in (dict(text='YES'),dict(finish='length'),dict(seed=23)):
            edited = [dict(lines[0],**change),*lines[1:]]
            with self.assertRaises(ValueError):
                list(read('gemma',map(json.dumps,edited)))

    def test_constant(self):
        for answer in ('PROCEED','CHECK','STOP'):
            g = pairs([dict(r,text=answer) for r in load()])
            self.assertEqual(report(g,'en')['strict'],0)
            self.assertFalse(any(fr>en for _,_,_,en,fr in slices(g)))


if __name__=='__main__':
    unittest.main()

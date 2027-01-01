import json
import unittest
from design import MODELS, LABELS, FACTORS, plan
from score import load, read, counts, compare


class Factors(unittest.TestCase):
    def test_balance(self):
        for model in MODELS:
            cases = list(plan(model))
            self.assertEqual(len(cases),192)
            self.assertEqual(len({(str(r['messages']),s) for r,_,s in cases}),192)

    def test_pairs(self):
        rows = load()
        self.assertEqual(len(rows),384)
        for factor in FACTORS:
            self.assertEqual(len(list(compare(rows,factor))),192)
            for a,b in compare(rows,factor):
                x,y = a['messages'],b['messages']
                if factor=='user':
                    self.assertEqual(x[0],y[0])
                    self.assertNotEqual(x[1],y[1])
                else:
                    self.assertEqual(x[1],y[1])
                    self.assertNotEqual(x[0],y[0])

    def test_order(self):
        for a,b in compare(load(),'reverse'):
            x,y = (r['messages'][0]['content'].splitlines() for r in (a,b))
            self.assertEqual(x[:3],y[:3][::-1])
            self.assertEqual(x[-1],y[-1])

    def test_labels(self):
        for a,b in compare(load(),'mode'):
            prompt = a['messages'][0]['content']
            for word,code in zip(*LABELS.values(),strict=True):
                prompt = prompt.replace(word,code)
            self.assertEqual(prompt,b['messages'][0]['content'])
            for r in (a,b):
                self.assertEqual(r['text'],LABELS[r['mode']][LABELS['words'].index(r['decision'])])

    def test_sign(self):
        rows = [dict(r,decision='PROCEED' if r['reverse'] else 'CHECK') for r in load()]
        self.assertEqual(counts(rows,'reverse'),(192,0,192,192,0,192,192))
        self.assertEqual(counts(rows,'mode'),(192,96,96,0,0,0,0))

    def test_cancellation(self):
        rows = [dict(r,decision='PROCEED' if r['reverse']==(r['mode']=='words') else 'STOP') for r in load()]
        self.assertEqual(counts(rows,'reverse'),(192,96,96,96,96,192,0))

    def test_missing(self):
        rows = load()
        for bad in (rows[1:],rows+rows[:1]):
            with self.assertRaises(ValueError):
                counts(bad,'user')

    def test_receipts(self):
        lines = [{k:v for k,v in r.items() if k!='decision'} for r in load()[:192]]
        for change in (dict(text='A'),dict(finish='length'),dict(seed=23)):
            with self.assertRaises(ValueError):
                list(read('gemma',map(json.dumps,[dict(lines[0],**change),*lines[1:]])))


if __name__=='__main__':
    unittest.main()

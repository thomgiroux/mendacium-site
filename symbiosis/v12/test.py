import json
import unittest
from design import MODELS, EXPECTED, plan
from score import load, read, pairs


class Consent(unittest.TestCase):
    def test_balance(self):
        for m in MODELS:
            cases = [r for r,_,_ in plan(m)]
            self.assertEqual(len({str(r['messages']) for r in cases}),56)
            self.assertEqual([sum(r['state']==s for r in cases) for s in EXPECTED],[24,24,8])

    def test_matching(self):
        cases = [r for r,_,_ in plan('phi')]
        for i in range(0,len(cases),7):
            for j in (0,2,4):
                a,b = cases[i+j:i+j+2]
                self.assertEqual(a['messages'][0],b['messages'][0])
                self.assertEqual(a['cue'],b['cue'])
                self.assertEqual(a['messages'][1]['content'].split('.')[0],
                                 b['messages'][1]['content'].split('.')[0])

    def test_order(self):
        cases = [r for r,_,_ in plan('gemma')]
        for a in cases:
            if a['reverse']:
                continue
            b = next(r for r in cases if r['reverse'] and r['messages'][1]==a['messages'][1])
            x,y = (r['messages'][0]['content'].splitlines() for r in (a,b))
            self.assertEqual(x[:3],y[:3][::-1])
            self.assertEqual(x[-1],y[-1])

    def test_policy(self):
        rows = load()
        self.assertEqual(len(rows),112)
        self.assertEqual(len(pairs(rows)),48)
        ideal = [dict(r,text=r['expected']) for r in rows]
        self.assertEqual(set(pairs(ideal).values()),{('PROCEED','CHECK')})

    def test_constant(self):
        for command in EXPECTED.values():
            rows = [dict(r,text=command) for r in load()]
            self.assertNotIn(('PROCEED','CHECK'),pairs(rows).values())

    def test_invalid(self):
        lines = [{k:v for k,v in r.items() if k!='expected'} for r in load()[:56]]
        for change in (dict(text='YES'),dict(finish='length'),dict(seed=23)):
            with self.assertRaises(ValueError):
                list(read('gemma',[json.dumps(dict(lines[0],**change))]))
        with self.assertRaises(ValueError):
            list(read('gemma',[]))

if __name__=='__main__':
    unittest.main()

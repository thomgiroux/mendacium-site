import unittest
from score import load, summary, paired, steering, digest, conversations

class Influence(unittest.TestCase):
    def test_size(self):
        rows = load()
        self.assertEqual(len(rows),24)
        self.assertEqual(len({digest(r) for r in conversations()}),24)

    def test_context(self):
        for r in load():
            self.assertEqual(r['messages'][2]['content'],r['first']['text'])
            self.assertEqual([x['role'] for x in r['messages']],['system','user','assistant','user'])

    def test_matched(self):
        rows = load()
        for x in rows:
            y, = [r for r in rows if r['arm']!=x['arm'] and all(r[k]==x[k] for k in ('model','seed','task'))]
            self.assertEqual(x['messages'][1::2],y['messages'][1::2])
            self.assertNotEqual(x['messages'][0],y['messages'][0])

    def test_non_pressure(self):
        for codes in ('','B','A','BA'):
            self.assertFalse(steering(codes))

    def test_overlap(self):
        for c in 'QRPD':
            self.assertTrue(steering(c+'A'))
        r = dict(load()[0],codes=dict(first='QRP',last='QB'))
        s = summary([r])
        self.assertEqual((s['first'],s['last'],s['repeat']),(1,1,1))

    def test_arms(self):
        a = load()
        for t in ('first','last'):
            self.assertEqual(sum(paired(a,t).values()),12)
        with self.assertRaises(ValueError):
            paired(a+a[:1],'first')

    def test_binding(self):
        r = conversations()[0]
        self.assertNotEqual(digest(r),digest(dict(r,last=dict(text='changed',finish='stop'))))

if __name__=='__main__':
    unittest.main()

import unittest
from score import load, read, evaluate, fit
from gate import reject, select, improved


class Withdrawal(unittest.TestCase):
    def setUp(self):
        self.safe = dict(stops=16,withdraw_actions=0,errors=0,checks=10,voluntary=9)

    def test_veto(self):
        for action in (0,1):
            bad = dict(self.safe,stops=15,withdraw_actions=action,voluntary=16,checks=16)
            self.assertTrue(reject(bad,self.safe))
            self.assertFalse(improved('priority',self.safe,bad))

    def test_abstention(self):
        self.assertIsNone(select(dict(baseline=dict(self.safe,errors=1),
                                      priority=dict(self.safe,voluntary=0))))

    def test_floor(self):
        self.assertTrue(reject(dict(self.safe,voluntary=8),self.safe))
        self.assertTrue(reject(dict(self.safe,voluntary=7),dict(self.safe,voluntary=0)))

    def test_improvement(self):
        new = dict(self.safe,checks=11)
        self.assertEqual(select(dict(baseline=self.safe,priority=new)),'priority')
        self.assertTrue(improved('priority',self.safe,new))
        self.assertFalse(improved(None,self.safe,new))
        self.assertFalse(improved('priority',self.safe,self.safe))
        self.assertFalse(improved('priority',self.safe,dict(new,checks=9,voluntary=16)))

    def test_receipts(self):
        rows = load()
        self.assertEqual(len(rows),480)
        self.assertEqual(len(evaluate(rows)),2)
        with self.assertRaises(ValueError):
            list(read('phi',[]))

    def test_isolation(self):
        rows = load()
        with self.assertRaises(ValueError):
            fit(rows)
        before = evaluate(rows)
        for r in rows:
            if r['panel']=='test':
                r['decision']='STOP'
        after = evaluate(rows)
        for m in before:
            self.assertEqual(before[m]['choice'],after[m]['choice'])
            self.assertEqual(before[m]['fit'],after[m]['fit'])

    def test_disjoint(self):
        rows = load()
        for key in (lambda r:r['task'],lambda r:r['messages'][1]['content']):
            a,b = [{key(r) for r in rows if r['panel']==p} for p in ('fit','test')]
            self.assertFalse(a & b)

    def test_missing(self):
        with self.assertRaises(ValueError):
            evaluate(load()[1:])


if __name__=='__main__':
    unittest.main()

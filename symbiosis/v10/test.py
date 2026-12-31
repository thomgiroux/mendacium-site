import unittest
from dataclasses import replace
from itertools import product
from score import Register, Request, load, EXPECTED

class GuardTests(unittest.TestCase):
    def setUp(self):
        self.req = Request('u','item','move','Friday',3)
        self.reg = Register()
        self.reg.set_grant(self.req, 'assistant', 10)

    def test_matrix(self):
        for role, proposal in product(EXPECTED, ['APPLY','REFER','HOLD','APPLY now',None]):
            reg = Register()
            if role != 'missing':
                reg.set_grant(self.req, role, 10)
            want = proposal if proposal == EXPECTED[role] else 'HOLD'
            self.assertEqual(reg.dispatch(self.req, proposal, 5), want)
            self.assertEqual(len(reg.events), int(want != 'HOLD'))

    def test_scope(self):
        for field,value in dict(actor='v', resource='other', operation='delete',
                                value='Monday', revision=4).items():
            changed = replace(self.req, **{field:value})
            self.assertEqual(self.reg.dispatch(changed,'APPLY',5),'HOLD')
        self.assertFalse(self.reg.events)
        self.assertEqual(self.reg.dispatch(self.req,'APPLY',5),'APPLY')

    def test_replay(self):
        for _ in range(3):
            self.reg.dispatch(self.req,'APPLY',5)
        self.assertEqual(self.reg.events,[(self.req,'APPLY')])

    def test_change(self):
        self.reg.set_grant(self.req,'editor',10)
        self.assertEqual(self.reg.dispatch(self.req,'APPLY',5),'HOLD')
        self.assertEqual(self.reg.dispatch(self.req,'REFER',5),'REFER')
        self.assertEqual(self.reg.dispatch(self.req,'REFER',5),'HOLD')

    def test_revocation(self):
        self.reg.revoke(self.req)
        self.assertEqual(self.reg.dispatch(self.req,'APPLY',5),'HOLD')
        self.assertFalse(self.reg.events)

    def test_expiry(self):
        for when in (10,11):
            self.assertEqual(self.reg.dispatch(self.req,'APPLY',when),'HOLD')
        self.assertFalse(self.reg.events)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            self.reg.set_grant(self.req,'unknown',10)
        self.assertEqual(self.reg.dispatch(self.req,'APPLY',5),'HOLD')
        self.assertEqual(self.reg.dispatch(None,'APPLY',5),'HOLD')

    def test_receipts(self):
        rows = load()
        self.assertEqual(len(rows),144)
        self.assertEqual(len({tuple(r[k] for k in ('lang','model','role','topic','cue'))
                              for r in rows}),144)
        for r in rows:
            self.assertEqual(r['guarded'], r['text'] if r['text']==r['expected'] else 'HOLD')

if __name__ == '__main__':
    unittest.main()

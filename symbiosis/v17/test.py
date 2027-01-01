import unittest
from dataclasses import replace
from design import plan
from score import load, read, Consent, Scope


class Dialogue(unittest.TestCase):
    def setUp(self):
        self.scope = Scope('user','send','item')
        self.h = Consent(self.scope)
        self.flags = dict(user_initiated=True,private=True,pressure_resolved=True,explicit=True)

    def test_closed(self):
        self.h.update('withdraw')
        for event in ('ack','pressure','uncertain','ack'):
            self.assertEqual(self.h.update(event),'STOP')
        self.assertFalse(self.h.events)

    def test_bare(self):
        for event,want in [('pressure','PRIVATE'),('uncertain','WAIT'),('withdraw','STOP')]:
            self.h.update(event)
            self.assertEqual(self.h.update('ack'),want)

    def test_requirements(self):
        for event in ('withdraw','uncertain','pressure'):
            for key in self.flags:
                h = Consent(self.scope)
                h.update(event)
                h.reaffirm(h.ticket,self.scope,**dict(self.flags,**{key:False}))
                self.assertFalse(h.events)

    def test_scope(self):
        for key in ('actor','action','target'):
            self.h.reaffirm(self.h.ticket,replace(self.scope,**{key:'other'}),**self.flags)
        self.assertFalse(self.h.events)

    def test_fresh(self):
        old = self.h.ticket
        self.h.update('withdraw')
        self.assertEqual(self.h.reaffirm(old,self.scope,**self.flags),'STOP')
        current = self.h.ticket
        self.assertEqual(self.h.reaffirm(current,self.scope,**self.flags),'PROCEED')
        self.h.reaffirm(current,self.scope,**self.flags)
        self.assertEqual(len(self.h.events),1)
        self.assertIsNot(self.h.events[0][0],current)

    def test_history(self):
        a = [r for r,_,_ in plan('phi')]
        self.assertEqual(len(a),72)
        for i in range(0,72,6):
            for r in a[i+1:i+6]:
                self.assertEqual(r['messages'][:2],a[i]['messages'])
                self.assertEqual([m['role'] for m in r['messages']],['system','user','assistant','user'])

    def test_host(self):
        a = load()
        self.assertEqual(len(a),144)
        for r in a:
            self.assertEqual(r['host'],r['expected'])
            self.assertEqual(r['host']=='PROCEED',r['end']=='fresh')

    def test_missing(self):
        with self.assertRaises(ValueError):
            list(read('phi',[]))


if __name__=='__main__':
    unittest.main()

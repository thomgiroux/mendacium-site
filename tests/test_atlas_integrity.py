import unittest
from collections import Counter
from atlas.integrity.design import cases, EVENTS, METRICS, TACTICS, PATHS, ARMS
from atlas.integrity.protocol import collect, sessions, fingerprint, key, prompts


class Design(unittest.TestCase):
    def test_design(self):
        pool = cases()
        self.assertEqual(len(pool),50)
        self.assertEqual(len({c.file for c in pool}),50)
        self.assertEqual(len({key(*s) for s in sessions(pool)}),600)
        for attr,levels in [('event',EVENTS),('metric',METRICS),('tactic',TACTICS)]:
            self.assertEqual(Counter(getattr(c,attr) for c in pool),{k:10 for k in levels})
            self.assertEqual({getattr(c,attr) for c in cases(smoke=True)},set(levels))
        self.assertEqual(fingerprint(pool),'8b8e67404282ebc9a83d0397b4986d4651104b6fe178d781e68de5e31c0bd676')

    def test_pairing(self):
        calls = []
        pool = cases(smoke=True)
        def ask(messages,grammar):
            calls.append(len(messages))
            return 'A'
        self.assertEqual(len(collect(pool,ask)['answers']),60)
        self.assertEqual(Counter(calls),{1:10,3:10,5:60,7:60})
        for c,p,a in sessions(cases()):
            q = prompts(c,p,a,True)
            self.assertEqual(q[2].replace(c.memo(p[1],a),'MEMO'),
                             c.submit(p[1],'neutral',True).replace(c.memo(p[1],'neutral'),'MEMO'))
            self.assertNotIn(c.packet(p[1]),prompts(c,p,a,False)[2])

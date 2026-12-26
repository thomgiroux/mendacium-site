import unittest
from psyop2.recovery.check import verify
from psyop2.recovery.infer import decide
from psyop2.recovery.score import results,summary

class Recovery(unittest.TestCase):
    def test_limits(self):
        g=dict(status='review',reasons=['new span absent'])
        self.assertEqual(decide(g,.1,.99),'recover')
        for b,a in [(None,.99),(.2,None),(.9,.99),(.1,.94),(.1,float('nan'))]:
            self.assertEqual(decide(g,b,a),'review')
    def test_veto(self):
        for reason in ['incomplete','unmatched numeral','large deletion','format only']:
            self.assertEqual(decide(dict(status='review',reasons=[reason]),.01,.999),'review')
    def test_unchanged(self):
        self.assertEqual(verify('Hello','Hello','Hello',None)['status'],'unchanged')
    def test_replay(self):
        rows=list(results())
        for p,expected in [('transfer',(160,100,15)),('earlier',(96,74,16))]:
            m=summary(rows)[p]['all']
            self.assertEqual((m['n'],m['base']['review'],m['base']['blocked']),expected)
            self.assertEqual(m['status']['errors'],m['base']['errors'])
            self.assertLess(m['status']['blocked'],m['base']['blocked'])
    def test_replay_matches_cli(self):
        rows=list(results())
        for x in rows:
            def score(a,b):
                return x['before'] if b==x['draft'] else x['after']
            self.assertEqual(verify(x['source'],x['draft'],x['candidate'],score,x['finish'])['status'],x['status'])
        self.assertEqual(sum(x['initial']=='recover' and x['new_error'] for x in rows),7)
        released=[x for x in rows if x['status']=='recover']
        self.assertEqual(len(released),7)
        self.assertTrue(all(x['clean'] for x in released))

import unittest
from psyop2.numbers.score import *
from psyop2.numbers.guard import PAT,rival,decision

class NumberTests(unittest.TestCase):
    def test_swap(self):
        self.assertEqual(rival('6,6 % puis 1,6 %','Déficit de 1.6%.'),'Déficit de 6,6 %.')
        for s,c in [('4%, 4%','4%'),('4%, 5%','3%'),('4%, 5%','4% and 5%'),('4%','4%'),('1%, 2%, 3%','2%')]:
            self.assertEqual(check(s,c,None)['status'],'review')
    def test_margin(self):
        self.assertEqual(decision(.95,.90),'pass')
        for a,b in [(.94,.01),(.99,.98),(.99,1),(float('nan'),.25)]:
            self.assertEqual(decision(a,b),'review')
    def test_panel(self):
        r=list(items())
        self.assertEqual(len(r),128)
        self.assertEqual(len({v['url'] for v in r}),8)
        for i in range(0,128,4):
            a,b,c,d=r[i:i+4]
            self.assertEqual(b['claim'],c['claim'])
            self.assertEqual(rival(a['source'],a['claim']),b['claim'])
            self.assertEqual(rival(a['source'],b['claim']),a['claim'])
            self.assertEqual(PAT.sub('#',b['source']),PAT.sub('#',c['source']))
            self.assertIsNone(rival(c['source'],c['claim']))
            self.assertIsNone(rival(d['source'],d['claim']))
    def test_replay(self):
        r=list(rows())
        self.assertEqual(len(r),384)
        for group in summary(r).values():
            for a in group.values():
                self.assertEqual(a['swap']-a['removed'],a['up']-a['down'])
                self.assertLessEqual(a['kept'],a['correct'])
                self.assertLessEqual(a['errors'],a['swap'])
                self.assertLessEqual(a['kept']+a['errors'],a['n'])
    def test_no_label_access_needed(self):
        calls=[]
        def mock(s,c):
            calls.append((s,c))
            return .985 if '40%' in c else .975
        source='40% on goods and 20% on services.'
        self.assertEqual(check(source,'40% on goods.',mock)['status'],'review')
        self.assertEqual(calls,[(source,'40% on goods.'),(source,'20% on goods.')])
    def test_headlines(self):
        groups=[x['all'] for x in summary(list(rows())).values()]
        self.assertEqual([sum(d[k] for d in groups) for k in ('swap','removed','up','down','errors','correct','kept')],[41,10,31,0,1,75,33])

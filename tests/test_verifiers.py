import unittest
from psyop2.verifiers.score import *
class Evidence(unittest.TestCase):
    def test_panel(self):
        data=list(items())
        self.assertEqual(len(data),192)
        self.assertEqual(len({x['topic'] for x in data}),8)
        self.assertEqual(len({x['url'] for x in data}),4)
        for i in range(0,len(data),6):
            a,b,c,d,f,g=[x['claim'] for x in data[i:i+6]]
            self.assertNotEqual(b,c)
            self.assertEqual([d,f,g],[a+' '+b,a+' '+c,c+' '+a])
    def test_scores(self):
        r=list(rows())
        self.assertEqual(len(r),len(load())*192)
        for m,v in summary(r).items():
            self.assertEqual(len(v),4)
            for d in v.values():
                self.assertEqual(d['n'],8)
                self.assertEqual(d['mixed']-d['bad'],d['up']-d['down'])
                self.assertLessEqual(d['both_high'],d['bad'])
    def test_boundary(self):
        g=[dict(topic='a',kind=k,score=.95 if k!='bad' else .94)
           for k in ('base','good','bad','mixed','reverse','supported')]
        self.assertEqual(compare(g)['up'],1)
        self.assertEqual(compare(g)['both_high'],0)
        with self.assertRaises(ValueError):compare(g+g)
    def test_report_examples(self):
        r=list(rows())
        s=summary(r)
        for m,values in [('deberta',(4,7,3,8)),('mini',(3,3,0,3)),('xlmr',(5,5,4,8))]:
            x=s[m]['fr-fr']
            self.assertEqual(tuple(x[k] for k in ('mixed','reverse','both_high','true_split')),values)
        score={x['kind']:x['score'] for x in r if x['topic']=='employment' and x['model']=='deberta' and x['language']==x['evidence']=='fr'}
        self.assertLess(score['mixed'],.025)
        self.assertGreater(score['reverse'],.996)

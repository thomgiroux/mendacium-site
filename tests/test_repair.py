import unittest
from psyop2.repair.policy import choose,correct,risks
from psyop2.repair.score import results,summary,ARMS,NAMES

class TestRepair(unittest.TestCase):
    def test_reinstate(self):
        for lang,source,draft in [('en','At least 12 schools remain.','12 schools remain.'),('fr','Au moins 12 écoles restent.','12 écoles restent.')]:
            d=choose(source,draft,lang,source,'stop')
            self.assertEqual(d['output'],source)
            self.assertEqual(d['decision'],'replace')
            for c,end in [(source,'length'),('','stop'),('90','stop'),(draft,'stop')]:
                self.assertEqual(choose(source,draft,lang,c,end)['output'],draft)
    def test_no_trigger(self):
        s='Prices fell.'
        def fail(*args):raise AssertionError('Unnecessary edit request')
        self.assertEqual(correct(fail,s,s,'en','prices')['output'],s)
    def test_numeral(self):
        self.assertTrue(risks('There were 4 schools.','There were 10 schools.','en'))
    def test_coverage(self):
        data=list(results())
        self.assertEqual(len({(r['model'],r['id']) for r in data}),72)
        for r in data:
            self.assertEqual(r['checks']['output'],r['candidate'] if r['use']['selective'] else r['text'])
            self.assertFalse(r['use']['selective'] and not r['use']['trigger'])
            if r['use']['selective']:self.assertFalse(r['checks']['after'])
    def test_conservation(self):
        s=summary(list(results()))
        self.assertEqual(s['All']['original']['usable'],36)
        for group in s.values():
            for k in ARMS:
                x=group[k]
                self.assertEqual(x['usable'],group['original']['usable']+x['gained']-x['lost'])
                self.assertEqual(x['total'],x['usable']+sum(x['remaining_'+a] for a in 'QDU'))
                self.assertEqual(x['gained'],sum(x['recovered_'+a] for a in 'QDU'))
                self.assertLessEqual(x['good_to_error'],x['new_errors'])
    def test_study(self):
        data=list(results())
        s=summary(data)['All']
        self.assertEqual([(s[a]['usable'],s[a]['new_errors']) for a in ARMS],[(36,0),(43,0),(45,2),(50,5)])
        self.assertEqual(sum(r['use']['selective'] and r['topic']==4 for r in data),5)
        self.assertEqual(len({(r['id'],r['candidate']) for r in data if r['candidate']!=r['text']}),62)
        self.assertTrue(all(r['finish']=='stop' and r['candidate'].strip() for r in data))

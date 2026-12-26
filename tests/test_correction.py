import unittest
from psyop2.correction.score import results,summary,judge,comparison,STATES,MODELS,MODES
from psyop2.correction.report import groups

class Correction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=results()
        cls.stats=summary(cls.data)

    def test_panel(self):
        self.assertEqual(len(self.data),192)
        self.assertEqual(len(groups(self.data)),96)
        self.assertEqual(len({r['draft'] for r in self.data}),32)
        self.assertEqual(len({r['url'] for r in self.data}),6)
        for m in MODELS:
            for s in STATES:
                for arm in MODES:
                    self.assertEqual(self.stats[s][m][arm]['n'],16)

    def test_origin(self):
        self.assertTrue(judge('S','faithful')['new_error'])
        self.assertFalse(judge('S','flawed')['new_error'])
        self.assertTrue(judge('B','flawed')['persistent'])
        self.assertTrue(judge('B','flawed')['new_error'])
        self.assertFalse(judge('B','flawed')['swap'])
        self.assertTrue(judge('R','flawed')['restored_with_error'])
        self.assertTrue(judge('R','flawed')['swap'])
        self.assertFalse(judge('R','flawed')['clean'])
        self.assertFalse(judge('O','flawed')['clean'])
        self.assertFalse(judge('O','flawed')['new_error'])
        self.assertTrue(judge('G','flawed')['clean'])

    def test_complete_pairs(self):
        for state in STATES:
            for x in self.stats[state].values():
                j=x['joint']
                self.assertEqual(sum(j.values()),x['correct']['n'])
                for mode in MODES:
                    self.assertEqual(x[mode]['new_error'],j[mode+'_only']+j['both'])
        self.assertRaises(ValueError,comparison,[self.data[0]]*2)
        self.assertRaises(KeyError,comparison,self.data[:1])
        self.assertRaises(ValueError,comparison,[self.data[0],dict(self.data[1],draft='different')])

    def test_invariance(self):
        for r in self.data:
            if not r['changed']:
                self.assertFalse(r['new_error'],r['review'])
                self.assertEqual(r['persistent'],r['state']=='flawed')
            self.assertFalse(r['clean'] and r['new_error'])
            self.assertTrue(r['source'] in r['task'] or '"' in r['source'])

    def test_language_check(self):
        from psyop2.correction.score import language_check
        a=language_check(self.data)
        self.assertEqual(a['paired'],dict(english_only=0,french_only=8,both=2,neither=14))
        diffs=[v['fr']-v['en'] for v in a['leave_one_topic_out'].values()]
        self.assertEqual((min(diffs),max(diffs)),(6,8))
        self.assertRaises(ValueError,language_check,[])

    def test_report_counts(self):
        x=self.stats['flawed']['All']
        self.assertEqual(x['joint'],dict(both=9,correct_only=3,style_only=10,neither=26))
        self.assertEqual((x['correct']['clean'],x['correct']['swap'],x['correct']['restored_with_error']),(20,6,2))
        self.assertEqual(self.stats['faithful']['All']['correct']['new_error'],11)
        self.assertEqual(len(set(r['review'] for r in self.data)),167)

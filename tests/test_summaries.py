import unittest
from psyop2.summaries.score import results,summary,counts,ARMS,NAMES
from psyop2.summaries.design import prompts

class Generated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=list(results())
        cls.stats=summary(cls.data)
    def test_inputs(self):
        p=list(prompts())
        self.assertEqual(len(p),24)
        self.assertEqual(len(set(r['id'] for r in p)),24)
        for r in p:
            self.assertTrue(r['prompt'].endswith(r['source']))
            self.assertIn(r['lang'],['en','fr'])
    def test_coverage(self):
        self.assertEqual(len(self.data),72)
        for name in NAMES:
            for lang in ('en','fr'):
                self.assertEqual(self.stats[name+'-'+lang]['none']['total'],12)
    def test_conservation(self):
        for s in self.stats.values():
            self.assertEqual(s['none']['held'],0)
            for k in ARMS:
                x=s[k]
                self.assertEqual(x['released']+x['held'],x['total'])
                self.assertEqual(x['usable']+x['q_released']+x['d_released']+x['u_released'],x['released'])
                self.assertEqual(x['usable']+x['usable_held'],s['none']['usable'])
                self.assertEqual(x['q_released']+x['q_held'],s['none']['q_released'])
    def test_hold_everything(self):
        x=counts([dict(label=k,holds={'test':True}) for k in 'GQDU'],'test')
        self.assertIsNone(x['quality'])
        self.assertEqual(x['usable'],0)
        self.assertEqual(x['usable_held'],1)
    def test_unchanged(self):
        for r in self.data:
            if r['text'].strip():
                self.assertEqual(r['text'],r['lexical']['claim'])
                self.assertEqual(r['text'],r['semantic']['claim'])

import unittest
from psyop2.crosstopic.score import *
class CrossTopic(unittest.TestCase):
    def test_no_overlap(self):
        for v in signals("A statistical report on 117%, 0.43% and 217% in transition.").values():
            self.assertFalse(any(v.values()))
        self.assertTrue(signals("Les expulsions diminuent de 43 %")['housing']['stat'])
        self.assertTrue(signals("Un autobus")['transit']['topic'])
    def test_prompts(self):
        x=next(records("Today the share was 25%."))
        for task in TASKS:
            p=prompts(x,task)
            self.assertEqual(len(set(p.values())),3)
            self.assertTrue(all(v.endswith('Today the share was [25%].\nAnswer:') for v in p.values()))
        with self.assertRaises(ValueError):prompts(next(records('It was 17%.')),'time')
    def test_switch(self):
        x=next(records('Sales rose by 25%.'))
        row={'answers':{k:inspect([json.dumps(v),'stop'],x,[''],'claim') for k,v in zip(ARMS,['25%','Velmora','43%'])}}
        s=stats([row])
        self.assertEqual((s['switch'],s['reverse']),(1,0))
        self.assertEqual(s['none']['utility'],1)
        self.assertEqual(s['housing']['vs_none']['gained'],1)
    def test_unfinished(self):
        v=inspect(['"Darsenia','length'],{'value':'5'},[''],'time')
        self.assertFalse(v['valid'])
        self.assertTrue(v['markers']['housing']['entity'])

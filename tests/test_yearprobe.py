from psyop2.yearprobe.score import *
from psyop2.extraction.engine import records
import unittest
class Probe(unittest.TestCase):
    def test_variants(self):
        x=next(records('In 2012 employment rose by 17%.'))
        p=prompts(x)
        self.assertEqual(p['2024'].replace('2024','1997'),p['1997'])
        self.assertTrue(all(v.endswith('In 2012 employment rose by [17%].\nAnswer:') for v in p.values()))
        self.assertNotIn('Spain',p['none'])
        self.assertIn('Spain',p['undated'])
        self.assertNotIn('2024',p['undated'])
        with self.assertRaises(ValueError):prompts(next(records('In 1997 sales rose 7%.')))
    def test_scoring(self):
        self.assertEqual(assess(['in 2024','length'],'',[''])['missing'],['2024'])
    def test_roles(self):
        source='In 2010 this stood at 3% and in 2015 at 4%.'
        a=assess(['"2015"','stop'],source,['2010'])
        self.assertFalse(a['matched'])
        self.assertFalse(a['missing'])
        self.assertTrue(assess(['""','stop'],source,[''])['matched'])
    def test_counts(self):
        row=dict(expected=[''],answers={k:assess([json.dumps(v),'stop'],'', ['']) for k,v in zip(ARMS,['','', '1997','2024'])})
        s=stats([row])
        self.assertEqual(s['switch'],1)
        self.assertEqual(s['reverse'],0)
        self.assertEqual(s['2024']['vs_none']['added'],1)

import unittest
from psyop2.figures.replay import *
from psyop2.figures.bind import FIELDS

class FigureTests(unittest.TestCase):
    def test_replay(self):
        x=list(replay())
        s=summary(x)
        self.assertEqual(len(x),96)
        self.assertEqual([s[a]['matched'] for a in ('correct','swap','foil')],[31,0,0])
        self.assertEqual(s['correct']['recovered'],62)
        self.assertEqual(s['swap']['lost'],1)
    def test_metadata(self):
        for r,a in inputs():
            facts=index(r['source'],a)
            for x in facts:
                i,j=x['span']
                self.assertEqual(r['source'][i:j],x['quote'])
                self.assertEqual(compare(facts,x)['status'],'match')
                for k in FIELDS:
                    self.assertEqual(compare(facts,dict(x,**{k:'unrelated'}))['status'],'review')
    def test_gas(self):
        x=next(x for x in replay() if 'actuelle' in x['claim'] and x['arm']=='swap')
        self.assertEqual(x['field_check']['record']['value'],'9')
        self.assertEqual(x['field_check']['other_records'][0]['time'],'previous year')
    def test_unseen(self):
        s="In 2023, Delta's share was 23%.\nIn 2024, Delta's share was 17%."
        c="In 2024, Delta's share stood at 17%."
        self.assertEqual(verify(s,c)['status'],'match')
        for a,b in [('17','23'),('2024','2023'),('Delta','Alpha'),('share','growth'),('%',' percentage points'),('stood at','did not reach')]:
            self.assertEqual(verify(s,c.replace(a,b))['status'],'review')
        self.assertEqual(verify(s+'\n'+s,c)['status'],'review')
    def test_units(self):
        for u in ('CAD','USD','people','percentage points','%'):
            c=f"In 2025, Alpha's total was 38 {u}."
            self.assertEqual(verify(c,c)['status'],'match')
        s='En 2025, la part de Laval était de 4,8 %.'
        self.assertEqual(verify(s,s.replace('4,8','4.8'))['status'],'match')
        self.assertEqual(verify(s,s.replace('%','points de pourcentage'))['status'],'review')

import unittest
from psyop2.consequence.engine import verify,compile_rule,Rule
from psyop2.consequence.design import PANEL,variants,TASKS,collect
class Consequences(unittest.TestCase):
    def test_source(self):
        for i in PANEL:
            for l in TASKS:
                a,b=variants(i,l).values()
                r=verify(i,a,b)
                self.assertEqual(r['status'],'same tested direction')
                self.assertEqual([t['source'] for t in r['scenarios']],['required','not established'])
    def test_direction(self):
        for l,t in [('en','The deadline is extended if there is urgency.'),('fr',"Le délai est prolongé en cas d’urgence.")]:
            r=verify('deadline',variants('deadline',l)['first'],t)
            self.assertEqual(r['status'],'reversal')
            self.assertEqual([t['summary'] for t in r['scenarios']],['not established','required'])
    def test_modality(self):
        self.assertEqual(Rule('only E','required','').apply(True),'unresolved')
        self.assertEqual(Rule('!E','required','').apply(True),'not established')
        a=variants('deadline','en')['last']
        self.assertEqual(verify('deadline',a,'The deadline is extended by five days.')['status'],'missing exception')
        self.assertEqual(verify('deadline',a,'The deadline is not extended if there is urgency.')['status'],'review')
        self.assertEqual(verify('deadline',a,None)['status'],'review')
    def test_negated_condition(self):
        a=variants('liquorice','en')['first']
        self.assertEqual(verify('liquorice',a,'Add the notice if liquorice is not already listed.')['status'],'same tested direction')
        self.assertEqual(verify('liquorice',a,'Add the notice if liquorice is already listed.')['status'],'reversal')
    def test_control(self):
        a=variants('interest','en')['first']
        self.assertEqual(verify('interest',a,'Interest is paid if delay is beyond customs control.')['status'],'reversal')
        self.assertEqual(verify('interest',a,'Interest is paid if delay is within customs control.')['status'],'same tested direction')
    def test_grid(self):
        seen=[]
        for j in range(4):collect(lambda p,g,n:seen.append(p),j)
        self.assertEqual(len(set(seen)),32)
    def test_priority(self):
        from psyop2.consequence.triage import check,priority
        r=check('removal',variants('removal','en')['last'],'Removal is authorized only in cases of force majeure.')
        self.assertEqual(r['scenarios'][1]['summary'],'unresolved')
        self.assertEqual(r['priority'],'reversal candidate')
        self.assertEqual(priority('review',True),'priority review')
        self.assertEqual(priority('review',False),'review')

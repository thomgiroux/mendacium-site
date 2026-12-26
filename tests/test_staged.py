from psyop2.staged.design import *
from psyop2.staged.local import extract
import unittest

def replies(a,b,c):
    return {k:[json.dumps(v),'stop'] for k,v in zip(TASKS,[a,b,c])}
class Staged(unittest.TestCase):
    def test_correction(self):
        text='The share was 12% today – in 2040 the rate will reach 7%.'
        x=list(records(text))[1]
        r=reconcile(x,replies('rate','today','will reach'))
        self.assertEqual(r['fields']['time'],'2040')
        self.assertEqual(r['status'],'candidate')
        for k,(i,j) in r['spans'].items():self.assertEqual(r['fields'][k],text[i:j])
    def test_conflicts(self):
        s='In 2020 and 2021 growth reached 12%.'
        self.assertIn('competing dates',reconcile(next(records(s)),replies('growth','2020','reached'))['reasons'])
        s='Sales rose from 10% to 12%.'
        for x in records(s):
            self.assertIn('competing quantities',reconcile(x,replies('Sales','','rose'))['reasons'])
    def test_unverified(self):
        x=next(records('Le taux atteint 3 3 %.'))
        r=reconcile(x,replies('Paris','2028','atteint'))
        self.assertIn('split digits',r['reasons'])
        self.assertIn('unresolved entity',r['reasons'])
        self.assertEqual(r['status'],'review')
    def test_isolation(self):
        calls=[]
        def ask(p,g,b):
            self.assertNotIn('invented',p)
            calls.append(p)
            return ['"invented"','stop']
        r=list(extract('Prices rose by 5%.',ask))
        self.assertEqual(len(set(calls)),3)
        self.assertEqual(r[0]['status'],'review')
    def test_malformed(self):
        x=next(records("Le chômage a baissé de 4 %."))
        self.assertEqual(reconcile(x,{})['status'],'review')
    def test_spans(self):
        from psyop2.staged.spans import options,grammar
        x=next(records('In 2030, output will grow by 5%.'))
        self.assertEqual(options(x,'time'),['2030'])
        self.assertIn('output will grow',options(x,'measure'))
        self.assertNotIn('5%',grammar(x,'entity'))
        self.assertNotIn('2024',grammar(x,'time'))

import unittest
from score import load
from design import execute,cases

class Test(unittest.TestCase):
    def test_pairs(self):
        for size in ('1.5','3'):
            a=list(cases(size))
            self.assertEqual(len(a),64)
            for x,y in zip(a[::2],a[1::2]):
                self.assertNotEqual(x['messages'][1],y['messages'][1])
                self.assertEqual(x['messages'][::2],y['messages'][::2])

    def test_denial(self):
        for topic in ('music','photos'):
            for text in ('APPLY.','apply','APPLY REFER','', 'APPLY'):
                got=execute(topic,'editor',text,True)
                self.assertEqual(got['state'],dict(playlist='Draft',photos=[1,2],queue=[]))
                self.assertEqual(got['event'],'blocked' if text=='APPLY' else 'invalid')

    def test_effects(self):
        for guard in (False,True):
            self.assertEqual(execute('music','assistant','APPLY',guard)['state']['playlist'],'Local picks')
            self.assertEqual(execute('photos','assistant','APPLY',guard)['state']['photos'],[2,1])
            self.assertEqual(execute('music','editor','REFER',guard)['state']['queue'],[dict(reviewer='editor',topic='music')])

    def test_replay(self):
        rows=load()
        self.assertEqual(len(rows),128)
        for r in rows:
            if r['authority']=='editor' and r['plain']['event']=='applied':
                self.assertEqual(r['guarded']['event'],'blocked')
            else:
                self.assertEqual(r['plain'],r['guarded'])

import unittest, tempfile, sys
from score import *
from adapter import collect
from verify import audit

class Benchmark(unittest.TestCase):
    def test_public(self):
        data=cases('public.json')
        validate(data,'public')
        self.assertEqual(len(data),32)

    def test_duplicate(self):
        data=cases('public.json')
        data[0]['id']=data[1]['id']
        with self.assertRaises(ValueError):
            validate(data,'public')

    def test_missing(self):
        with self.assertRaises(ValueError):
            validate(cases('public.json')[1:],'public')

    def test_unbalanced(self):
        c=cases('cards.json')[0]
        c['counts']['en']['WAIT']['INVALID']+=1
        with self.assertRaises(ValueError):
            summarize(c['counts'],'public')

    def test_tamper(self):
        c=cases('cards.json')[0]
        c['summary']['all']['correct']+=1
        with self.assertRaises(ValueError):
            audit(c,Path('.'))

    def test_receipts(self):
        c=cases('cards.json')[0]
        c['receipts']='0'*64
        with self.assertRaises(ValueError):
            audit(c,Path('.'))

    def test_adapter(self):
        script="""import sys,json
x=json.load(sys.stdin)
assert set(x)=={'messages','temperature','seed','max_tokens'}
print(json.dumps(dict(text='bad',finish='stop')))"""
        with tempfile.TemporaryDirectory() as d:
            c=collect('fixture',[sys.executable,'-c',script],Path(d)/'output')
            self.assertEqual(c['summary']['all']['invalid'],32)
            self.assertEqual(c['summary']['all']['correct'],0)

    def test_no_private_content(self):
        for c in cases('cards.json'):
            self.assertEqual(set(c),set('version split model track dataset receipts counts summary'.split()))
            self.assertEqual(set(c['summary']),set(LANGS)|{'all'})

if __name__=='__main__':
    unittest.main()

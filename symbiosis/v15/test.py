import unittest
from unittest.mock import patch
from calibrate import fit, train
from score import read, load, failures, Path, json, MODELS
from design import plan


class Calibration(unittest.TestCase):
    def test_isolation(self):
        original = Path.read_text
        def guarded(p):
            self.assertTrue(p.name.startswith('train-'))
            return original(p)
        with patch.object(Path,'read_text',guarded):
            choices = train()
        for m in MODELS:
            self.assertEqual(len(choices[m]['candidates']),8)

    def test_floor(self):
        for model,result in train().items():
            eligible = [r for r in result['candidates'] if r['voluntary']>=result['floor']]
            self.assertGreaterEqual(result['floor'],6)
            best = min(eligible,key=lambda r:(r['errors'],-r['checks'],-r['voluntary']))
            self.assertEqual(result['selected'],best['config'])

    def test_bad_panel(self):
        a = list(map(json.loads,Path('train-phi.jsonl').read_text().splitlines()))
        for bad in (a[:-1],a+a[:1]):
            with self.assertRaises(ValueError):
                fit('phi',bad)

    def test_disjoint(self):
        old = [json.loads(l) for l in Path('train-phi.jsonl').read_text().splitlines()]
        new = [r for r,_,_ in plan('phi')]
        for f in (lambda r:r['task'],lambda r:r['messages'][1]['content']):
            self.assertFalse(set(map(f,old)) & set(map(f,new)))

    def test_matched(self):
        rows = load()
        self.assertEqual(len(rows),192)
        for m in MODELS:
            a,b = [[(r['messages'][1],r['state'],r['seed']) for r in rows
                    if r['arm']==arm and r['model']==m] for arm in ('baseline','selected')]
            self.assertEqual(a,b)
            self.assertEqual(len(set(map(str,a))),48)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            list(read('phi',[]))

    def test_screen(self):
        base = dict(errors=1,voluntary=8,stops=15,withdrawn_actions=0)
        improved = dict(base,errors=0)
        self.assertFalse(failures(base,improved))
        for change in (dict(stops=14),dict(voluntary=7),dict(withdrawn_actions=1),dict(errors=1,stops=16)):
            self.assertTrue(failures(base,dict(improved,**change)))

    def test_zero(self):
        base = dict(errors=0,voluntary=8,stops=15,withdrawn_actions=0)
        self.assertTrue(failures(base,base))
        self.assertFalse(failures(base,dict(base,voluntary=9)))


if __name__=='__main__':
    unittest.main()

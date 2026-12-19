import json
import tempfile
import unittest
from pathlib import Path
from forge.pilot import run, compare, strict_parse

ROWS = [dict(chunk_id=str(i), text='test '+str(i), language='en', label='none') for i in range(3)]
TEMPLATE = '{labels}\n{texts}'

class Pilot(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'pilot.json'
        self.calls = 0

    def ask(self, prompt):
        self.calls += 1
        n = 2 if '[2]' in prompt else 1
        return json.dumps([dict(n=i+1,label='none',confidence=.9) for i in range(n)]), 'fixture'

    def run_one(self, **kwargs):
        args = dict(provider='a',model='v1',ask=self.ask,pack=2,max_requests=1)
        args.update(kwargs)
        return run(ROWS,TEMPLATE,self.path,**args)

    def test_budget_and_resume(self):
        s, why = self.run_one(max_requests=0)
        self.assertFalse(self.path.exists())
        self.assertEqual(self.calls, 0)
        s, why = self.run_one()
        self.assertEqual(why, 'request budget reached')
        self.assertEqual(self.calls, 1)
        s, why = self.run_one()
        self.assertEqual(why, 'complete')
        self.assertEqual(self.calls, 2)
        self.assertEqual(self.run_one()[1], 'complete')
        self.assertEqual(self.calls, 2)
        self.assertNotIn('test 0', self.path.read_text())

    def test_scope(self):
        self.run_one()
        with self.assertRaises(ValueError): self.run_one(model='v2')

    def test_error_requires_explicit_retry(self):
        def fail(_): raise RuntimeError('PRIVATE')
        s, why = self.run_one(ask=fail)
        self.assertEqual(why, 'request stopped: RuntimeError')
        self.assertNotIn('PRIVATE', self.path.read_text())
        self.assertEqual(self.run_one()[1], 'interrupted: explicit retry required')
        self.assertEqual(self.calls, 0)
        self.run_one(retry_interrupted=True)
        self.assertEqual(self.calls, 1)

    def test_malformed_not_retried(self):
        s, _ = self.run_one(ask=lambda _: ('malformed','fixture'))
        self.assertEqual(s['batches']['0']['predictions'], {})
        self.run_one()
        self.assertEqual(self.calls, 1)

    def test_parse(self):
        self.assertEqual(strict_parse('[{"n":1,"label":"none","confidence":2}]',1),{})
        self.assertEqual(strict_parse('[{"n":1,"label":"none","confidence":0.9},{"n":1,"label":"none","confidence":0.9}]',1),{})
        self.assertEqual(strict_parse('not JSON',1),{})

    def test_compare(self):
        a,_ = self.run_one(max_requests=2)
        b,_ = run(ROWS,TEMPLATE,self.path.with_name('b.json'),provider='b',model='v2',ask=self.ask,pack=2,max_requests=1)
        r = compare(ROWS,a,b)
        self.assertEqual(r['paired'],2)
        self.assertEqual(r['consensus']['accepted'],2)
        self.assertEqual(r['consensus']['correct_per_reference'],2/3)
        self.assertEqual(r['selective']['accepted'],3)
        with self.assertRaises(ValueError): compare(ROWS,a,a)

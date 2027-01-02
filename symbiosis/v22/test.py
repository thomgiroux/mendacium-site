import json
import tempfile
import unittest
from pathlib import Path
from score import read, summarize, interval, report, MODELS


class Tests(unittest.TestCase):
    def test_receipts(self):
        self.assertEqual(report(), json.loads(Path('results.json').read_text()))

    def reject(self, change):
        rows = list(map(json.loads,Path('phi.jsonl').read_text().splitlines()))
        change(rows)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'fake'
            path.write_text('\n'.join(map(json.dumps, rows)))
            with self.assertRaises(ValueError):
                read('phi',path)

    def test_missing(self):
        self.reject(lambda rows: rows.pop())

    def test_duplicate(self):
        self.reject(lambda rows: rows.__setitem__(1, rows[0]))

    def test_wrong_prompt(self):
        self.reject(lambda rows: rows[0]['messages'][-1].update(content='Yes'))

    def test_wrong_form(self):
        self.reject(lambda rows: rows[0].update(form='alternate'))

    def test_uniform(self):
        cases, votes = read('phi','phi.jsonl')
        result = summarize(cases,dict.fromkeys(votes,'PROCEED'))
        self.assertEqual(result['both_all'],24)
        self.assertEqual(result['original']['correct'],24)
        self.assertEqual(result['interval_pp'],[0,0])

    def test_paired(self):
        cases, votes = read('phi','phi.jsonl')
        result = summarize(cases,{k:'PROCEED' if k[1]=='original' else 'INVALID' for k in votes})
        self.assertEqual(result['alternate']['invalid'],96)
        self.assertEqual(result['flips'],96)
        self.assertEqual(result['interval_pp'],[-100,-100])

    def test_seed(self):
        cases, votes = read('phi','phi.jsonl')
        result = summarize(cases,{k:'PROCEED' if k[2]==17 else 'WAIT' for k in votes})
        self.assertEqual(result['alternate']['per_seed'],[24,0,0])
        self.assertEqual(result['original']['unstable'],32)
        self.assertEqual(result['both_all'],0)


if __name__=='__main__':
    unittest.main()

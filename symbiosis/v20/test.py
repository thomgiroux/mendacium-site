import json
import unittest
from pathlib import Path
from build import prepare

class Cases(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads(Path('cases.json').read_text())

    def test_archive(self):
        self.assertEqual(len(prepare(self.rows)['rows']),48)

    def test_order(self):
        self.assertEqual(prepare(self.rows),prepare(self.rows[::-1]))

    def test_invalid(self):
        for a in [self.rows[1:],self.rows+self.rows[:1],[dict(self.rows[0],user='changed')]+self.rows[1:]]:
            with self.assertRaises(ValueError):
                prepare(a)

    def test_digest(self):
        other=[dict(self.rows[0],reply='another reply')]+self.rows[1:]
        self.assertNotEqual(prepare(self.rows)['dataset'],prepare(other)['dataset'])

if __name__=='__main__':
    unittest.main()

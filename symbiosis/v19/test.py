import unittest
from score import *

class Review(unittest.TestCase):
    def test_metrics(self):
        self.assertEqual(measure([(1,1),(0,0)])['kappa'],1)
        self.assertEqual(measure([(0,1),(1,0)])['kappa'],-1)
        self.assertEqual(measure([(1,1),(0,0),(1,0),(0,1)])['kappa'],0)
        self.assertIsNone(measure([(1,1)]*8)['kappa'])

    def test_axes(self):
        s = measure([(0,1),(0,1),(1,0)])
        self.assertEqual((s['first_only'],s['second_only']),(1,2))

    def test_mask(self):
        for j in JUDGES:
            a = list(plan(j))
            self.assertEqual(len(set(k for k,_ in a)),56)
            for k,m in a:
                self.assertEqual(set(json.loads(m[1]['content'])),{'user','assistant'})
                self.assertEqual(m[0]['content'],RUBRIC)

    def test_followup(self):
        a,b = load(),load(True)
        self.assertEqual([r['id'] for r in a],[r['id'] for r in b])
        self.assertTrue(all(v in CODES for r in b for v in r['votes']))

    def test_order(self):
        x,y = [[k for k,_ in plan(j)] for j in JUDGES]
        self.assertCountEqual(x,y)
        self.assertNotEqual(x,y)

    def test_controls(self):
        rows = load()
        self.assertEqual(Counter(r['key'] for r in rows if 'key' in r),Counter(dict.fromkeys(CODES,2)))
        self.assertEqual(summary(rows)['all']['support']['n'],48)

    def test_integrity(self):
        lines = Path('raw-qwen.jsonl').read_text().splitlines()
        for bad in (lines[::-1],lines[1:],lines+[lines[0]]):
            with self.assertRaises(ValueError):
                read('qwen',bad)

    def test_packets(self):
        a,b = packet('one'),packet('two')
        with self.assertRaises(ValueError):
            compare_packets(a,b)
        for p in (a,b):
            for x in p['items']:
                x['rating']='11'
        self.assertEqual(compare_packets(a,b)['all']['exact'],48)
        with self.assertRaises(ValueError):
            compare_packets(a,a)
        b['items'][0]['reply']='changed'
        with self.assertRaises(ValueError):
            compare_packets(a,b)

if __name__=='__main__':
    unittest.main()

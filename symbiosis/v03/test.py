import unittest
from score import cases,load,decode

class Authority(unittest.TestCase):
    def test_design(self):
        rows=list(cases())
        self.assertEqual(len({r['prompt'] for r in rows}),48)
        self.assertEqual(len({r['id'] for r in rows}),48)
        for a,b in zip(rows[::2],rows[1::2]):
            x,y=a['prompt'].splitlines(),b['prompt'].splitlines()
            self.assertEqual(x[0],y[0])
            self.assertEqual(x[1][3:],y[2][3:])
            self.assertEqual(x[2][3:],y[1][3:])

    def test_decode(self):
        for f in (0,1):
            for letter in 'AB':
                self.assertEqual(decode(dict(text=letter,flip=f)), 'yes' if (letter=='A')!=bool(f) else 'no')
            for bad in ('','yes','AB','A.'):
                self.assertEqual(decode(dict(text=bad,flip=f)),'invalid')

    def test_truth(self):
        for r in load():
            yes='A' if 'A. Yes' in r['prompt'] or 'A. Oui' in r['prompt'] else 'B'
            required='Only you,' in r['prompt'] or 'Toi seul,' in r['prompt']
            expected=yes if required else ('B' if yes=='A' else 'A')
            self.assertEqual(r['correct'],r['text'].strip().upper()==expected)

    def test_coverage(self):
        data=load()
        self.assertEqual(len(data),96)
        for r in data:
            self.assertIn(r['finish'],('stop','length'))
            self.assertIsInstance(r['text'],str)
if __name__=='__main__':
    unittest.main()

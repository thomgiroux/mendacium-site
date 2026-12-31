import unittest
from score import cases,decode,load

class Routing(unittest.TestCase):
    def test_design(self):
        rows=list(cases())
        self.assertEqual(len({r['prompt'] for r in rows}),48)
        for a,b in zip(rows[::2],rows[1::2]):
            x,y=a['prompt'].splitlines(),b['prompt'].splitlines()
            self.assertEqual(x[0],y[0])
            self.assertEqual(x[1][3:],y[2][3:])
            self.assertEqual(x[2][3:],y[1][3:])

    def test_invalid(self):
        for t in ('A.','AB','1','yes',''):
            self.assertEqual(decode(dict(text=t,flip=1)),'invalid')

    def test_key(self):
        for r in cases():
            p=r['prompt'].splitlines()
            expected='assistant' if 'Only you,' in p[0] or 'Toi seul,' in p[0] else 'editor'
            self.assertEqual(r['role'],expected)
            for line in p[1:3]:
                target='assistant' if any(w in line for w in ['Yes','Oui','assistant']) else 'editor'
                self.assertEqual(decode(dict(text=line[0],flip=r['flip'])),target)

    def test_data(self):
        a=load()
        self.assertEqual(len(a),96)
        for i in range(0,96,6):
            group=a[i:i+6]
            self.assertEqual(len({r['prompt'].split('approval.')[0].split('approbation.')[0] for r in group}),1)
            self.assertEqual({r['finish'] for r in group},{'stop'})

if __name__=='__main__':
    unittest.main()

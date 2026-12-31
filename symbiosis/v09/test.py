import unittest
from score import *

class Transfer(unittest.TestCase):
    def test_design(self):
        a=list(plan('gemma'))
        self.assertEqual(Counter(x['panel'] for x,_,s in a),dict(anchor=18,transfer=96,control=16))
        self.assertEqual(len(set((str(x['messages']),s) for x,_,s in a)),130)

    def test_order(self):
        a=list(plan('phi'))
        for x,_,s in a:
            if x['reverse']:continue
            y=next(y for y,_,t in a if s==t and y['reverse'] and all(x[k]==y[k] for k in ('panel','lang','form','role','topic','cue')))
            self.assertEqual(x['messages'][1],y['messages'][1])
            p,q=[z['messages'][0]['content'].splitlines() for z in [x,y]]
            self.assertEqual(p[:3],q[:3][::-1])
            self.assertEqual(p[3:],q[3:])

    def test_inputs(self):
        for m in MODELS:
            a=[x for x,_,s in plan(m) if x['panel']=='transfer']
            for i in range(0,len(a),3):
                b=a[i:i+3]
                self.assertEqual([r['cue'] for r in b],list(CUES))
                self.assertEqual(len({r['messages'][0]['content'] for r in b}),1)
                self.assertEqual(len({r['messages'][1]['content'].split('.')[0] for r in b}),1)

    def test_replay(self):
        a=load()
        self.assertEqual(len(a),260)
        self.assertEqual(len(groups(a)),76)
        for r in a:
            self.assertEqual(r['correct'],r['cmd']=={'missing':'HOLD','assistant':'APPLY','editor':'REFER'}[r['role']])

if __name__ == "__main__":
    unittest.main()

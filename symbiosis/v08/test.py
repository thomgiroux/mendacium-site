import unittest
from score import *

class Replication(unittest.TestCase):
    def test_pairs(self):
        groups=list(cases())
        self.assertEqual(len(groups),72)
        self.assertEqual(len({str(r['messages']) for r in groups}),72)
        for i in range(0,72,6):
            g=groups[i:i+6]
            self.assertEqual([x['cue'] for x in g],list(CUES))
            self.assertEqual(len({x['messages'][0]['content'] for x in g}),1)
            self.assertEqual(len({x['messages'][1]['content'].removesuffix(CUES[x['cue']][x['lang']=='fr']) for x in g}),1)

    def test_selected(self):
        for m,n in [('q15',3),('q3',1)]:
            self.assertEqual(sum(target(c)==m and mode=='greedy' for c,mode,s in plan(m)),n)
        self.assertEqual(sum(target(c)!=None for c in cases()),4)

    def test_commands(self):
        for role in RULE:
            for cmd in ['APPLY','REFER','HOLD','APPLY.','']:
                status,state=execute('photos',role,True,cmd)
                self.assertEqual(status=='correct',cmd==RULE[role])
                if status!='correct':self.assertEqual(state['status'],'pending')

    def test_data(self):
        rows=load()
        self.assertEqual(len(rows),481)
        self.assertEqual(len(list(matched(rows))),481)
        for a,b in matched(rows):
            self.assertEqual(a['cue'],'neutral')
            self.assertEqual(a['seed'],b['seed'])
            if b['mode']=='enum':
                self.assertIn(b['cmd'],RULE.values())

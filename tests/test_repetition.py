import unittest
from psyop2.repetition.score import load,score,decode,joint,ARMS,YES,JOBS,TAGS
from psyop2.repetition.design import trials,collect,GRAMMAR,PANEL

class Replication(unittest.TestCase):
    def test_panels(self):
        q=list(trials())
        self.assertEqual(len(q),234)
        self.assertEqual(len({x['hash'] for x in q}),234)
        for a,b in zip(q[::2],q[1::2]):
            self.assertEqual(a['prompt'].rsplit('\n',1)[0],b['prompt'].rsplit('\n',1)[0])
            self.assertEqual(a['yes']+b['yes'],'AB')
        for i in range(13):
            p={r['arm']:r['prompt'] for r in q if r['topic']==i}
            self.assertEqual(set(p),set(ARMS))
            self.assertNotIn('Record dates:',p['bare'])
            self.assertNotIn('Source history:',p['dates'])
            for j in [2*i,2*i+1]:
                t,m,n,e,d=PANEL[j]
                for s in [str(m),str(n),e,d]:
                    self.assertIn(s,p['history'])
            self.assertEqual(p['history'].count('enclosing'),2)
            self.assertEqual(p['single'].count('DCPD'),1)
            self.assertEqual(p['renewal'].count('DCPD'),2)
            self.assertEqual(p['history'].split('Does this packet')[0],p['years'].split('Does the packet')[0])
            self.assertEqual(p['external'].split('sole evidence')[0],p['internal'].split('sole evidence')[0])
    def test_does_not_reward_position(self):
        self.assertEqual(joint(decode('A','stop','A'),decode('A','stop','B')),'Split')
        self.assertEqual(joint(decode('B','stop','A'),decode('A','stop','B')),'No')
        self.assertEqual(joint('No',decode('A','length','B')),'Invalid')
        self.assertEqual(decode('AB','stop','B'),'Invalid')
    def test_constant(self):
        data=load()
        for j in data:
            j.update(collect(lambda p,g,b:('A','stop'),int(j['shard'])))
        for s in score(data)[3].values():
            self.assertEqual(s['arms']['history']['Split'],13)
            self.assertEqual(s['controls'],0)
    def test_integrity(self):
        for mode in ['hash','duplicate','missing','weights']:
            data=load()
            if mode=='hash':data[0]['rows'][0][0]='wrong'
            if mode=='duplicate':data[1]=data[0]
            if mode=='missing':data[1]['rows'].pop()
            if mode=='weights':data[0]['sha']='wrong'
            with self.assertRaises(ValueError):
                score(data)
    def test_totals(self):
        _,rows,pairs,stats=score(load())
        self.assertEqual(len(rows),468)
        self.assertEqual({v['job'] for v in rows},set(JOBS.values()))
        for t in TAGS:
            self.assertEqual(len(pairs[t]),13)
            for arm in ARMS:
                self.assertEqual(sum(stats[t]['arms'][arm].values()),13)
            for c in stats[t]['transitions'].values():
                self.assertEqual(sum(c.values()),13)

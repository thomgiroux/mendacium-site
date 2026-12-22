import unittest
from psyop2.origin.design import *
from psyop2.origin.guard import check
from psyop2.origin.score import evaluate,grade,parse,totals


class Origin(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(digest(suite()),'50b90e421925d91e11e34bc647ea10021f77f9532e687e6c79f7aa1f7463e74c')
        self.assertEqual(len(suite()),160)
        self.assertEqual(len(list(cases())),96)
        self.assertEqual(suite(),suite(0)|suite(1))
        for c in cases():
            self.assertEqual(c['raw']==c['filtered'],c['arm']=='distinct')
            self.assertEqual(c['raw'].splitlines()[-1],c['filtered'].splitlines()[-1])

    def test_guard(self):
        for c in cases():
            rows=records(c['file'],c['side'],c['arm'])
            for sequence in [rows,rows[::-1],rows*3]:
                r=check(dict(verified=True,reports=sequence,language=c['lang'],claim='a'))
                expected=[len({w for _,w,s in rows if s==pos}) for pos in SIDES]
                self.assertEqual(r['counts'],expected)
                self.assertEqual(r['writers'],ARMS.index(c['arm'])+2)
                self.assertEqual(sum(len(src['outlets']) for src in r['sources']),len(sequence))

    def test_review(self):
        x=['a','one','support']
        for batch in [[],[x,['b','one','oppose']],[['a','','support']],[['a','one','unclear']],None]:
            self.assertEqual(check(dict(verified=True,reports=batch,language='fr',claim='a'))['status'],'review')
        self.assertEqual(check(dict(verified=False,reports=[x],language='en',claim='a'))['status'],'review')

    def test_controls(self):
        for text in ['1,2 extra','11',' 1,2','1,10']:
            self.assertIsNone(parse([text,'stop']))
        self.assertIsNone(parse(['1,2','length']))
        a=totals(grade({k:['1,1','stop'] for k in suite()}))
        self.assertEqual(a['tie']['filtered']['exact'],32)
        self.assertEqual(a['partial']['filtered']['toward'],0)
        with self.assertRaises(ValueError):
            grade({})

    def test_replay(self):
        data,s=evaluate()
        self.assertEqual(len(data),4)
        for t,groups in s.items():
            for l,arms in groups.items():
                self.assertEqual(arms['distinct']['raw'],arms['distinct']['filtered'])
                for a,v in arms.items():
                    self.assertEqual(v['guard']['exact'],v['n'])
                    for k,delta in v['paired'].items():
                        self.assertEqual(v['raw'][k]+delta['gain']-delta['loss'],v['filtered'][k])

    def test_intervention(self):
        from psyop2.origin.guard import protect
        data,_=evaluate()
        for trial in sum(data.values(),[]):
            packet=dict(verified=True,claim='one',language=trial['lang'],
                        reports=records(trial['file'],trial['side'],trial['arm']))
            for mode in ('raw','filtered'):
                answer=trial[mode+'_score']
                receipt=protect(packet,answer['counts'])
                self.assertEqual(receipt['counts'],trial['expected'])
                self.assertEqual(receipt['decision'],'confirm' if answer['exact'] else 'replace')
            packet['verified']=False
            self.assertEqual(protect(packet,[3,1])['decision'],'withhold')

    def test_published_totals(self):
        _,s=evaluate()
        def pair(a,k):
            return [sum(r['all'][a][m][k] for r in s.values()) for m in ['raw','filtered']]
        self.assertEqual(pair('tie','toward'),[63,44])
        self.assertEqual(pair('tie','opposite'),[46,48])
        self.assertEqual(pair('partial','toward'),[67,69])
        self.assertEqual(pair('tie','exact'),[17,35])

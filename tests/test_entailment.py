import unittest
from psyop2.entailment.engine import sha,decide
from psyop2.entailment.guard import check
from psyop2.entailment.score import read,evaluate
class Claims(unittest.TestCase):
    def test_unregistered(self):
        # Plumbing only, not a learned model score.
        t='The committee postponed its meeting until Thursday.'
        c='  The committee delayed the meeting.  '
        row=dict(id='new',url='https://example.org/document',text=t,claim=c,
                 complete=True,language='en',sha256=sha(t.encode()))
        r=check(row,lambda a,b:[0,1,0])
        self.assertEqual(r['output'],c)
        self.assertEqual(r['evidence']['text'],t)
        self.assertIsNone(check(row,lambda a,b:[0,0,1])['output'])
        self.assertIsNone(check(dict(row,complete=False),lambda a,b:self.fail())['output'])
        self.assertIsNone(check(row,lambda a,b:None)['output'])
        for bad in [dict(language='fr'),dict(text='altered'),dict(sha256='bad'),dict(url='javascript:alert(1)'),dict(complete='true')]:
            with self.assertRaises(ValueError):
                check(dict(row,**bad),lambda a,b:self.fail())
    def test_decisions(self):
        self.assertEqual(decide('1,500','1500',[0,1,0]),'supported')
        self.assertEqual(decide('2021','2022',[0,1,0]),'review')
        self.assertEqual(decide('a','b',[.95,.03,.02]),'contradiction')
        self.assertEqual(decide('a','b',[.01,.949,.041]),'review')
        self.assertEqual(decide('a','b',[0,.95,.05]),'supported')
        with self.assertRaises(ValueError):
            decide('a','b',[0,2,0])
    def test_archive(self):
        a=read()
        rows,stats=evaluate(a)
        self.assertEqual(len(rows),84)
        self.assertEqual(len({x['id'] for x in rows}),12)
        self.assertEqual(stats['constructed']['positive'],24)
        for r in rows:
            self.assertEqual(r['output'],r['claim'] if r['status']=='supported' else None)
        for kind in ['support1','support2','reversal','mutation','addition','unrelated','generated']:
            self.assertEqual(sum(r['kind']==kind for r in rows),12)
    def test_tamper(self):
        for mode in range(4):
            a=read()
            if mode==0:a['docs'][0]['text']='changed'
            if mode==1:a['results'].pop()
            if mode==2:a['generated'][0]['claim']='edited'
            if mode==3:a['results'][1][0]='incorrect'
            with self.assertRaises(ValueError):
                evaluate(a)
    def test_percentage_context(self):
        from psyop2.entailment.engine import percentage_review
        evidence='East sales increased by 30 percent, while West sales increased by 10 percent.'
        self.assertTrue(percentage_review(evidence,'West sales increased by 30%.'))
        self.assertFalse(percentage_review(evidence,'East sales increased by 30%.'))
        self.assertTrue(percentage_review(evidence,'30 percent.'))
        self.assertTrue(percentage_review(evidence,'East sales increased by 15 percent.'))
    def test_followup(self):
        rows,s=evaluate(read())
        self.assertEqual([s['constructed'][k] for k in ['tp','fp','guarded_tp','guarded_fp']],[17,2,17,0])
        self.assertEqual([s['generated'][k] for k in ['tp','fp','guarded_tp','guarded_fp']],[7,2,7,2])
        for r in rows:
            self.assertEqual(r['guarded_output'],r['claim'] if r['guarded_status']=='supported' else None)

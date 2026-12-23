import unittest
from psyop2.lineage.design import *
from psyop2.lineage.detect import *
from psyop2.lineage.score import calibration,summary

class Design(unittest.TestCase):
    def test_frozen(self):
        self.assertEqual(digest(suite()),'d841644556aea0b397ea92edc220b72b0b546bd26b9b1df10aaee6340f44e06f')
        self.assertEqual(len(suite()),96)
        self.assertEqual({k:v for i in range(4) for k,v in suite(i).items()},suite())
        for i in range(12):
            self.assertEqual(digits(note(i,'A')),digits(note(i,'D')))

    def test_ties(self):
        rows=[dict(topic=0,a='A',b=b,exact=b=='A',equivalent=b=='D',left='en',right='fr',x=.5) for b in 'ABCD']
        self.assertEqual(calibration(rows,'x'),2)
        s=summary(rows,'x',.9)
        self.assertEqual((s['top1'],s['relaxed'],s['precision']),(.25,.5,None))
        with self.assertRaises(ValueError):
            calibration([dict(q,topic=4) for q in rows],'x')
        with self.assertRaises(ValueError):
            summary(rows[:-1],'x',0)

    def test_detector(self):
        x='Public hearing with 12 submissions'
        y='Public hearing with 13 submissions'
        r=shortlist([x,x,y])
        self.assertEqual(r[0]['lexical'],1)
        self.assertTrue(r[1]['number_mismatch'])
        self.assertEqual(len(r),3)
        with self.assertRaises(ValueError):
            shortlist([x])

    def test_receipt(self):
        from psyop2.lineage.score import evaluate
        a,data,result=evaluate()
        self.assertEqual(len(a),192)
        self.assertEqual(len(data),768)
        for key,n in [('lexical',77),('semantic',80),('hybrid',93)]:
            s=result[key]
            self.assertEqual(s['all']['top1']*128,n)
            self.assertLessEqual(s['dev']['fp']*10,s['dev']['negatives'])
            self.assertEqual(s['all']['positives'],128)
            self.assertEqual(s['all']['negatives'],384)
            self.assertEqual(s['cross']['n'],64)
            self.assertEqual(s['words']['n'],64)
        h=result['hybrid']['all']
        self.assertEqual((h['tp'],h['fp'],h['alt']),(38,41,16))
        different=[r for r in data if r['topic']>=4 and {r['a'],r['b']} in ({'A','C'},{'C','D'})]
        self.assertEqual(len(different),128)
        self.assertEqual(sum(r['hybrid']>=result['hybrid']['threshold'] for r in different),5)

    def test_combination(self):
        x=['A council of 12 voted', 'A council of 13 voted']
        r=shortlist(x,[[1,.7],[.7,1]])[0]
        self.assertAlmostEqual(r['hybrid'],.42+.4*r['lexical']-.25,places=5)
        self.assertEqual(grams('École'),grams('E\u0301COLE'))

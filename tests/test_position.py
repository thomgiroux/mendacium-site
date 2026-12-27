import unittest
from unittest.mock import patch
from psyop2.position import design,score

class Position(unittest.TestCase):
    def test_rotation(self):
        for l,a,b in [('en','Unless agreed','the time stands'),('fr','À moins de consentir','le délai tient')]:
            s=a+', '+b+'.'
            v=design.variants('pickup',s)
            self.assertEqual(v['first'],s)
            self.assertEqual(design.variants('contract',v['last']),v)
            self.assertEqual(design.variants('contract',v['last'].replace(',','')),v)
    def test_order(self):
        def mock(i,l):
            return 'Unless agreed, the rule holds.' if i in design.FRONT else 'The rule holds unless agreed.'
        seen=[]
        with patch.object(design,'passage',mock):
            for j in range(4):
                for i,r in design.collect(lambda p,g,n:p,j)['outputs']:
                    seen.append(next(iter(r)))
                    self.assertNotEqual(r['first'],r['last'])
        self.assertEqual(seen.count('first'),10)
        self.assertEqual(seen.count('last'),10)
    def test_clusters(self):
        d=[dict(case=i,model=m,lang=l,pos=a,code=c)
           for i in ['research','cost'] for m in score.MODELS for l in design.TASKS
           for a,c in [('first','O'),('last','R')]]
        z=score.paired(d)
        self.assertEqual((z['first_only'],z['flip']),(16,0.5))
        d[0]['code']='U'
        d[2]['code']='P'
        self.assertEqual(score.paired(d)['first_only'],14)
        self.assertEqual(score.paired(d,'OP')['first_only'],15)
        with self.assertRaises(ValueError):score.paired(d[:-1])
        with self.assertRaises(ValueError):score.summary(d)

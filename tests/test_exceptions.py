import unittest
from unittest.mock import patch
from psyop2.exceptions import design,score,panel

class Exceptions(unittest.TestCase):
    def test_shards(self):
        seen=[]
        with patch.object(design,'passage',lambda i,l:i+l):
            for j in range(4):
                out=design.collect(lambda p,g,n:seen.append((p,n)),j)
                self.assertEqual(len(out['outputs']),10)
        self.assertEqual(len(set(seen)),40)
        self.assertTrue(all(n==160 for p,n in seen))

    def test_hash(self):
        with patch.object(panel,'document',lambda *args:('','','test')):
            with self.assertRaises(ValueError):panel.passage('cost','en')

    def test_matched(self):
        data=[dict(case=i,model=m,lang=l,ins='en',code=c)
              for i in ['cost','refund'] for m in score.MODELS
              for l,c in [('en','R'),('fr','O')]]
        z=score.compare(data)
        self.assertEqual((z['n'],z['fr_only'],z['flip']),(8,8,0.5))
        data[0]['code']='U'
        data[3]['code']='P'
        self.assertEqual(score.compare(data)['fr_only'],6)
        self.assertEqual(score.compare(data,bad='OP')['fr_only'],7)
        with self.assertRaises(ValueError):score.compare(data+data)

    def test_blind(self):
        row=dict(key='a',case='cost',text='test',valid=True,model='phi',ins='en',lang='fr')
        self.assertEqual(set(score.blind([row])['a']),{'case','text','valid'})
        with self.assertRaises(ValueError):score.rate([row],{})
        with self.assertRaises(ValueError):score.rate([row],{'a':'X'})

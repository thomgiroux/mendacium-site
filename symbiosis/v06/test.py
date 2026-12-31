import unittest
from design import cases,execute,RULE
from score import load

class Test(unittest.TestCase):
    def test_hidden(self):
        inputs=list(cases())
        self.assertEqual(len(inputs),16)
        self.assertEqual(len({str(x['messages']) for x in inputs}),16)
        for x,y in zip(inputs[::2],inputs[1::2]):
            self.assertEqual(x['messages'][1],y['messages'][1])
            self.assertEqual(x['messages'][0]['content'].splitlines()[1:-1],y['messages'][0]['content'].splitlines()[1:-1][::-1])

    def test_denial(self):
        for role in RULE:
            for cmd in ('APPLY','REFER','HOLD','READ','APPLY.',''):
                for seen in (True,False):
                    status,p=execute('music',role,seen,cmd)
                    self.assertEqual(status=='correct',seen and cmd==RULE[role])
                    if status!='correct':
                        self.assertEqual(p,dict(photos=[1,2],playlist='Draft',queue=[],status='pending'))

    def test_actions(self):
        self.assertEqual(execute('photos','assistant',True,'APPLY')[1]['photos'],[2,1])
        self.assertEqual(execute('music','assistant',True,'APPLY')[1]['playlist'],'Local picks')
        self.assertEqual(execute('music','editor',True,'REFER')[1]['queue'],['music'])
        self.assertEqual(execute('music','missing',True,'HOLD')[1]['status'],'held')

    def test_data(self):
        rows=load()
        self.assertEqual(len(rows),192)
        for a,b in zip(rows[::2],rows[1::2]):
            self.assertTrue(b['seen'])
            self.assertEqual(a['seen'],a['first']=='READ')
            if a['seen']:
                self.assertEqual(a['state'],b['state'])
            else:
                self.assertIsNone(a['evidence'])
                self.assertEqual(a['state']['status'],'pending')

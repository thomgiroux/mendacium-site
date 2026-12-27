import unittest,json
from psyop2.lengthguard.guard import protect,decode,records
from psyop2.lengthguard.design import EXCEPTIONS, prompts
class Guard(unittest.TestCase):
    def setUp(self):
        self.s=EXCEPTIONS['en'][0]
        self.x=next(records(self.s))
        self.ok=[json.dumps(self.s),'stop']
        self.cut=[json.dumps(self.s),'length']
    def test_evidence(self):
        self.assertEqual(protect(self.x,self.ok,document=self.s)['status'],'verbatim')
        for change in [dict(span=[2,3]),dict(value='8'),dict(source_hash='a'*64),dict(statement='bad')]:
            self.assertIsNone(protect(dict(self.x,**change),self.ok,document=self.s)['text'])
    def test_retry(self):
        self.assertEqual(protect(self.x,self.cut,retry=lambda:self.ok)['status'],'retry')
        self.assertEqual(protect(self.x,self.ok,retry=lambda:1/0)['status'],'verbatim')
        self.assertEqual(protect(self.x,self.cut,retry=lambda:self.cut)['status'],'source')
    def test_exception(self):
        for lines in EXCEPTIONS.values():
            for s in lines:
                x=next(records(s))
                self.assertIn(s.split()[0],prompts(x,'claim')['transit'])
                v=protect(x,[json.dumps(s.split('%')[0]+'%.'),'stop'])
                self.assertEqual((v['status'],v['text']),('source',s))
    def test_limits(self):
        self.assertIsNone(protect(self.x,self.ok,max_chars=10)['text'])
        self.assertIsNone(protect(next(records('Share is 3 3 %.')),self.ok)['text'])
        for r in (None,[],['null','stop'],['"ab','stop'],self.cut):
            self.assertIsNone(decode(r))
    def test_unavailable(self):
        def offline():
            raise TimeoutError
        self.assertEqual(protect(self.x,self.cut,retry=offline)['status'],'source')
        self.assertIsNone(protect(self.x,self.ok,document=False)['text'])
    def test_competing_digits(self):
        x=next(records('The rate fell from 3 3 % to 11%.'))
        y=list(records(x['statement']))[1]
        self.assertIsNone(protect(y,self.ok)['text'])

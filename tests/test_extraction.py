import unittest
from psyop2.extraction.engine import records,check,decode,extract

class Extraction(unittest.TestCase):
    def test_language(self):
        s='En 2010, environ 3,2 % des emplois. Today almost 19 percent of jobs.'
        a,b=records(s)
        self.assertEqual(a['value'],'3.2')
        self.assertEqual(a['bound'],'environ')
        self.assertEqual(b['bound'],'almost')
        for x in (a,b):
            i,j=x['span']
            self.assertEqual(s[i:j],x['quote'])
            self.assertTrue(s.startswith(x['statement'],x['start']))
    def test_output(self):
        x={'statement':'Canada reported 25% growth.'}
        for output in [('broken','stop'),('["Canada","","growth"]','length'),('["Japan","","growth"]','stop')]:
            self.assertEqual(decode(x,output)['status'],'review')
        self.assertEqual(decode(x,('["Canada","","growth"]','stop'))['status'],'candidate')
    def test_matches(self):
        s='River transport grew by 30%. Air traffic fell by 40%.'
        self.assertEqual(check(s,'River transport grew by 40%.'),'review')
        self.assertEqual(check(s,'River transport grew by 30%.'),'candidate')
        self.assertEqual(check(s+s,'River transport grew by 30%.'),'review')
    def test_screen(self):
        from psyop2.extraction.screen import verify,split_digit
        self.assertTrue(split_digit(next(records('Exports are 3 3 % of GDP.'))))
        s='Today residents account for 22% of sales – in 2040 residents will account for 15% of sales.'
        self.assertEqual(verify(s,'Residents will account for 22% of sales in 2040.'),'review')
        self.assertEqual(verify(s,'Residents will account for 15% of sales in 2040.'),'candidate')

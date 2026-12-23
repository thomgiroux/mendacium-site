import unittest
from psyop2.notices.report import archive,evaluate,credit,page,THRESHOLD,PANEL

class TestNotices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=archive()
        cls.groups,cls.stats=evaluate(cls.data)

    def test_panel(self):
        self.assertEqual(len({r['sha256'] for r in self.data['docs']}),52)
        self.assertEqual(len({r[0] for r in PANEL}),13)
        for r in self.data['docs']:
            self.assertNotRegex(r['text'],r'\d|DCPD|enclosed notice')
        for g in self.groups:
            self.assertEqual([sum(r[k] for r in g) for k in ['exact','family','same_year']],[1,2,13])

    def test_credit(self):
        self.assertEqual(credit([dict(x=1,y=True),dict(x=1,y=False)],'x','y'),.5)
        self.assertEqual(self.stats['hybrid'],dict(exact=12.5,family=25,dated=25,ties=23))
        self.assertEqual(self.stats['twins'],12)

    def test_missing(self):
        self.assertEqual(self.stats['missing_flags'],8)
        self.assertEqual(self.stats['dated_missing'],0)
        self.assertEqual(self.stats['true_flags'],8)

    def test_integrity(self):
        altered=archive()
        altered['docs'][0]['text']+='!'
        with self.assertRaises(AssertionError):
            evaluate(altered)

    def test_reader(self):
        html=page(self.data,self.groups,self.stats)
        self.assertEqual(html.count('<details>'),26)
        self.assertEqual(html.count('✓ DCPD'),0)
        self.assertEqual(html.count('<tr><th>✓ '),26)
        self.assertNotIn('<script',html)

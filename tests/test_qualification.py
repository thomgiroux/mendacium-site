import unittest
from psyop2.qualification.guard import check
from psyop2.qualification.score import archive,decisions,summary,counts,LABELS
from psyop2.qualification.run import panel,read

class Qualification(unittest.TestCase):
    def test_units(self):
        for s,c in [('It may rain.','It will rain.'),('All except seniors qualify.','All qualify.'),
                    ('Up to 12 sites.','At least 12 sites.'),('Only if residents apply, they qualify.','They qualify.'),
                    ('Most states agree.','All states agree.')]:
            self.assertEqual(check(s,c)['action'],'review')
            self.assertEqual(check(s,c)['claim'],c)
            self.assertEqual(check(s,c)['evidence'],s)
            self.assertEqual(check(s,s)['action'],'no flag')
        self.assertEqual(check('It may rain.','It might rain.')['action'],'no flag')
        with self.assertRaises(ValueError):
            check('','It rains.')

    def test_panel(self):
        rows=panel()
        self.assertEqual(len(set(r['source'] for r in rows)),22)
        old=read()['docs']
        for r in rows[:16]:
            self.assertTrue(any(d['raw_sha256']==r['raw_sha256'] and d['url']==r['url'] for d in old))
            self.assertFalse(any(d['text'] in r['source'] or r['source'] in d['text'] for d in old))

    def test_scores(self):
        rows=decisions(archive())
        s=summary(rows)
        self.assertEqual(s['New']['Rules'],dict(n=16,passed=12,altered_accepted=0,faithful_held=4))
        self.assertEqual(s['Replay']['Rules']['n'],6)
        for r in rows:
            for m in LABELS:
                d=r['models'][m]
                self.assertFalse(d['guard'][1])
                self.assertFalse(any(b and not a for a,b in zip(d['base'],d['guard'])))

    def test_counts(self):
        self.assertEqual(counts([(True,True),(False,False),(False,True),(True,False)]),
                         dict(n=4,passed=1,faithful_held=2,altered_accepted=2))

import unittest
from psyop2.transfer.guard import check
from psyop2.transfer.score import results,summary,compare,MODELS,STATES

class Transfer(unittest.TestCase):
    def test_insert(self):
        for s,d in [('At least 15 sites remain.','15 sites remain.'),('Au moins 15 sites restent.','15 sites restent.')]:
            self.assertEqual(check(s,d,s)['status'],'accept')
            self.assertEqual(check(s,d,s,'length')['output'],d)
            self.assertEqual(check(s,d,'')['output'],d)
            self.assertEqual(check(s,s,s)['status'],'unchanged')
            self.assertEqual(check(s,d,s+' World record.')['status'],'review')
            self.assertEqual(check(s,s,d)['status'],'review')

    def test_no_new_number(self):
        self.assertIn('unmatched numeral',check('Only 2 homes.','Only 2 homes.','Only 12 homes.')['reasons'])
        self.assertRaises(ValueError,check,'','D','C')

    def test_balanced(self):
        data=results()
        self.assertEqual(len({(x['model'],x['id'],x['state']) for x in data}),160)
        self.assertEqual(len({r['url'] for r in data}),4)
        s=summary(data)
        for state in STATES:
            for m in MODELS:
                for l in ['en','fr']:self.assertEqual(s[state][m][l]['n'],8)
            self.assertEqual(s[state]['Returning']['all']['n'],48)
            self.assertEqual(s[state]['Added']['all']['n'],32)
        self.assertRaises(ValueError,compare,data[:1])

    def test_decisions(self):
        for r in results():
            g=r['guard']
            if g['status']=='accept':
                self.assertEqual(r['final'],r['raw'])
                self.assertEqual(g['output'],r['proposal'])
            else:
                self.assertEqual(g['output'],r['draft'])
                self.assertEqual(r['final']['usable'],r['state']=='faithful')
                self.assertFalse(r['final']['new_error'])
            if r['draft']==r['proposal']:
                self.assertFalse(r['raw']['new_error'])
                self.assertEqual(r['raw']['usable'],r['state']=='faithful')
    def test_counts(self):
        s=summary(results())
        for state in STATES:
            for group in s[state].values():
                for arm in ['raw','final']:
                    paired=group[arm+'_pairs']
                    self.assertEqual(sum(paired.values()),group['en']['n'])
                    for l in ['en','fr']:
                        self.assertEqual(paired[l+'_only']+paired['both'],group[l][arm]['new_error'])

    def test_frozen_results(self):
        from psyop2.transfer.diagnostic import diagnostics
        s=summary(results())
        self.assertEqual(s['overall']['blocked_errors'],30)
        self.assertEqual(s['overall']['blocked_repairs'],15)
        self.assertEqual(s['overall']['final']['usable'],99)
        self.assertEqual(diagnostics()['exclude_one_topic_per_35']['modality'],{'en':4,'fr':8})
        self.assertEqual(diagnostics()['earlier']['blocked_repairs'],16)

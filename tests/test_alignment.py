import unittest
from psyop2.alignment.score import results,summarize,stratum
from psyop2.alignment.guard import decide,clauses
from psyop2.alignment.collect import url

class Alignment(unittest.TestCase):
    def test_scope(self):
        for lang,s,c in [('en','Costs could rise. Jobs grew.','Jobs grew.'),('fr','Le coût pourrait augmenter. Les emplois progressent.','Les emplois progressent.')]:
            x=decide(s,c,lang,[.1,1])
            self.assertTrue(x['baseline'])
            self.assertFalse(x['aligned'])
            self.assertEqual(x['evidence'],[c])
            self.assertEqual(decide(s,c,lang,[.98,1])['selected'],[0,1])
            self.assertEqual(decide(s,c,lang,[.12,.23])['action'],'review')
            self.assertRaises(ValueError,decide,s,c,lang,[1])

    def test_edits(self):
        for lang,s,c in [('fr','Au moins 15 sites.','15 sites.'),('en','At least 15 sites.','15 sites.')]:
            self.assertEqual(decide(s,c,lang,[.99])['action'],'review')
            self.assertEqual(decide(s,s,lang,[1])['action'],'no flag')

    def test_panel(self):
        rows=results()
        self.assertEqual(len(rows),64)
        for lang in ['en','fr']:
            group=[r for r in rows if stratum(r)==lang]
            self.assertEqual({r['topic'] for r in group},set(range(1,19)))
            self.assertEqual(len({r['url'] for r in group}),3)
            for r in group:
                self.assertEqual(url(r['speech'],lang),r['url'])
                self.assertIn(r['faithful'],r['source'])
                self.assertIn(r['control'],r['source'])
                self.assertNotIn(r['altered'],r['source'])

    def test_counts(self):
        stats=summarize(results())
        for lang in ['en','fr']:
            self.assertEqual(stats[lang]['aligned'],dict(n=18,passed=17,faithful_flags=0,control_flags=0,missed=1))
            self.assertEqual(stats[lang+'-extra']['aligned']['n'],6)
        self.assertEqual(stats['dev']['aligned']['passed'],13)

    def test_offline(self):
        from psyop2.alignment.lexical import check
        for r in results():
            for d in r['decisions'].values():
                v=check(r['source'],d['claim'],'en' if r['lang']=='dev' else r['lang'])
                self.assertEqual(v['flags'],d['lexical'])
                self.assertEqual(v['action']=='review',bool(d['lexical']))

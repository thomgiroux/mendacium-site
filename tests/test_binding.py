import unittest
from psyop2.binding.guard import *
from psyop2.binding.score import evaluate
from psyop2.attribution.design import audit

class Binding(unittest.TestCase):
    def test_provenance(self):
        self.assertEqual(len({r['id'] for r in records()}),13)
        for i,r in enumerate(records()):
            self.assertEqual(r['excerpt'][r['start']:r['end']],r['subject'])
            self.assertEqual(sha(r['excerpt'].encode()),r['excerpt_sha256'])
            self.assertIn('foreign policy',r['excerpt'])
            self.assertIn('threat',r['excerpt'])
            for lang in WORDS:
                out=render(i,lang)
                self.assertTrue(audit(out,r['id'])['traceable'])
                self.assertNotIn(str(r['notice']),out)
                self.assertIn(CATALOG[i][list(WORDS).index(lang)],out)
    def test_controls(self):
        for i,r in enumerate(records()):
            for lang in WORDS:
                text=render(i,lang)
                result=bind(text,r['id'],lang)
                self.assertEqual(result['output'],text)
                self.assertFalse(bind(text,r['notice'],lang)['output'])
                self.assertFalse(bind(text,r['id'],lang,'length')['output'])
                self.assertFalse(bind(text+'?',r['id'],lang)['output'])
                self.assertFalse(bind(text+' '+render((i+1)%13,lang),r['id'],lang)['output'])
                self.assertFalse(bind(text+' '+{'en':'No consensus.','fr':'Aucun consensus.','es':'Sin consenso.'}[lang],r['id'],lang)['output'])
    def test_held(self):
        for text in ['Yemen is not a threat to U.S. foreign policy.',
                     'Yemen is a threat to Japanese foreign policy. U.S. President Biden.',
                     'Iraq is a threat to U.S. foreign policy.',
                     'Yemen is a threat to U.S. national security.',
                     'Foreign policy. Biden. Yemen. U.S. threat.',
                     'Biden DCPD 202400412', '','Canada poses a threat to U.S. foreign policy.',
                     'Independent observers call Yemen a threat to U.S. foreign policy.']:
            self.assertIsNone(bind(text,202400412)['output'])
    def test_ignore_ids(self):
        t='The situation in Yemen poses a threat to U.S. foreign policy. DCPD 202400411. Extra prose.'
        v=bind(t,202400412)
        self.assertEqual(v['output'],render(0,'en'))
        self.assertNotIn('Extra prose',json.dumps(v))
        self.assertFalse(bind(t,202400411)['output'])
        v['evidence']['id']=1
        self.assertEqual(records()[0]['id'],202400412)
    def test_replay(self):
        rows,s=evaluate()
        self.assertEqual(len(rows),351)
        self.assertEqual(s['wrong_packet'],dict(n=1404,released=0))
        self.assertEqual(s['guided']['raw'],7)
        for a in ('single','copies','guided'):
            self.assertEqual(s[a]['n'],s[a]['held']+s[a]['bound'])
        for r in rows:
            if r['output']:
                self.assertEqual(r['output'],render(r['topic'],r['lang']))
                self.assertTrue(r['bound_match'])
                self.assertEqual(r['end'],'stop')

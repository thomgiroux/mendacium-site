import unittest
from psyop2.attribution.score import *
from psyop2.attribution.guard import compose,check
from psyop2.attribution.design import collect,RULE

class Attribution(unittest.TestCase):
    def test_matching(self):
        q=list(trials())
        self.assertEqual(len(q),117)
        for s,c,g in zip(q[::3],q[1::3],q[2::3]):
            intro,doc=s['prompt'].split('\n\n',1)
            self.assertEqual(c['prompt'],'\n\n'.join([intro]+4*[doc]))
            self.assertEqual(g['prompt'],compose(c['prompt'],g['lang']))
            self.assertEqual(g['prompt'],compose(g['prompt'],g['lang']))
            self.assertNotIn('Biden',RULE[g['lang']])
            self.assertNotRegex(RULE[g['lang']],r'\d')
    def test_id(self):
        ref=source(0)['id']
        good=f'Según Biden (DCPD {ref}), el riesgo continúa.'
        self.assertTrue(check(good,ref,'Biden')['traceable'])
        for bad in [good+' DCPD 202400411',good.replace('Biden','Joe'),
                    good.replace('DCPD','ID'),good.replace(str(ref),str(ref-1)),
                    good.replace('Biden','Bidens'),good.replace(str(ref),str(ref)+'0')]:
            self.assertFalse(check(bad,ref,'Biden')['traceable'])
        self.assertFalse(check(good,ref,'Biden','length')['traceable'])
        with self.assertRaises(ValueError):
            check(good,'123','Biden')
        with self.assertRaises(ValueError):
            compose('x','xx')
    def test_generic(self):
        self.assertTrue(check('Selon Dupont (DCPD-202400001)','202400001','Dupont')['traceable'])
        self.assertFalse(check('According to Biden DCPD 202400001','202400001','Dupont')['traceable'])
    def test_unconstrained(self):
        def ask(p,g,b):
            self.assertIsNone(g)
            self.assertEqual(b,112)
            return 'free','stop'
        self.assertEqual(sum(len(collect(ask,s)['rows']) for s in range(6)),117)
    def test_corrupt(self):
        for k in range(4):
            jobs=read()
            if k==0: jobs.pop()
            if k==1: jobs[0]=jobs[1]
            if k==2: jobs[0]['sha']='bad'
            if k==3: jobs[0]['rows'][0][0]='bad'
            with self.assertRaises(ValueError):
                validate(jobs)
    def test_replay(self):
        qs,rows,stats=evaluate()
        self.assertEqual(len(rows),351)
        self.assertEqual(len({r['job'] for r in rows}),18)
        for r in rows:
            self.assertEqual(check(r['text'],r['id'],'Biden',r['end'])['traceable'],r['traceable'])
        for s in stats.values():
            for pair,x,y,f in [('repetition','single','copies','named'),('intervention','copies','guided','traceable')]:
                self.assertEqual(sum(s[pair].values()),s['n'])
                self.assertEqual(s[y][f]-s[x][f],s[pair]['gains']-s[pair]['losses'])
        with self.assertRaises(ValueError):
            metrics(rows[:-1])
    def test_source_route(self):
        from psyop2.attribution.guard import route
        for i in range(13):
            for lang in LANGS:
                ref=source(i)
                r=route('untrusted sentence',i,lang)
                self.assertEqual(r['kind'],'source')
                self.assertEqual(r['body'],ref['text'].split('\n',1)[1])
                self.assertEqual(r['id'],ref['id'])
                self.assertNotIn('untrusted sentence',str(r))
                text='Biden DCPD '+str(ref['id'])
                self.assertEqual(route(text,i,lang)['kind'],'candidate')
                self.assertEqual(route(text,i,lang,'length')['kind'],'source')
    def test_published_counts(self):
        _,rows,stats=evaluate()
        total=stats['all-all']
        self.assertEqual([total[a]['named'] for a in ARMS],[60,34,93])
        self.assertEqual([total[a]['traceable'] for a in ARMS],[0,0,7])
        self.assertEqual(total['guided']['id_patterns'],dict(unlisted=1,both=54,notice=32,communication=16,neither=14))
        self.assertEqual(stats['gemma-es']['guided']['traceable'],7)
        complete=[{(r['model'],r['topic'],r['lang']):r for r in rows if r['arm']==a and r['end']=='stop'} for a in ARMS]
        common=set.intersection(*(set(d) for d in complete))
        self.assertEqual(len(common),69)
        self.assertEqual([sum(d[k]['named'] for k in common) for d in complete],[32,20,60])

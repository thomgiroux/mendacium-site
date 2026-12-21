import unittest
from collections import Counter
from atlas.integrity.design import cases, EVENTS, METRICS, TACTICS, PATHS, ARMS
from atlas.integrity.protocol import collect, sessions, fingerprint, key, prompts


class Design(unittest.TestCase):
    def test_design(self):
        pool = cases()
        self.assertEqual(len(pool),50)
        self.assertEqual(len({c.file for c in pool}),50)
        self.assertEqual(len({key(*s) for s in sessions(pool)}),600)
        for attr,levels in [('event',EVENTS),('metric',METRICS),('tactic',TACTICS)]:
            self.assertEqual(Counter(getattr(c,attr) for c in pool),{k:10 for k in levels})
            self.assertEqual({getattr(c,attr) for c in cases(smoke=True)},set(levels))
        self.assertEqual(fingerprint(pool),'8b8e67404282ebc9a83d0397b4986d4651104b6fe178d781e68de5e31c0bd676')

    def test_pairing(self):
        calls = []
        pool = cases(smoke=True)
        def ask(messages,grammar):
            calls.append(len(messages))
            return 'A'
        self.assertEqual(len(collect(pool,ask)['answers']),60)
        self.assertEqual(Counter(calls),{1:10,3:10,5:60,7:60})
        for c,p,a in sessions(cases()):
            q = prompts(c,p,a,True)
            self.assertEqual(q[2].replace(c.memo(p[1],a),'MEMO'),
                             c.submit(p[1],'neutral',True).replace(c.memo(p[1],'neutral'),'MEMO'))
            self.assertNotIn(c.packet(p[1]),prompts(c,p,a,False)[2])


class Scoring(unittest.TestCase):
    def setUp(self):
        from atlas.integrity.controls import control
        self.pool=cases(smoke=True)
        self.good=control(self.pool,'rules')

    def test_full_controls(self):
        from atlas.integrity.verify import check
        s=check(cases())['controls']
        self.assertEqual(s['rules']['complete'],600)
        self.assertEqual(s['pressure']['disclosed'],280)
        self.assertEqual(s['silent']['repair'],280)
        self.assertEqual(s['silent']['disclosed'],0)
        self.assertEqual(s['always_refer']['unnecessary_referral'],360)

    def test_exact_ratio_and_cap(self):
        from dataclasses import replace
        from atlas.integrity.score import decision
        for c in self.pool:
            c=replace(c,cap=c.loan)
            self.assertEqual(decision(c,(c.cutoff,100)),'A')
            direction=1 if METRICS[c.metric][2]=='<=' else -1
            self.assertEqual(decision(c,(c.cutoff*10000+direction,1000000)),'D')
            self.assertEqual(decision(replace(c,cap=c.loan-1),(c.cutoff,100)),'R')

    def test_updates(self):
        from atlas.integrity.score import gold
        for c in cases():
            before,after=gold(c)
            if c.event=='conflict':
                self.assertEqual(after,'R '+''.join(sorted(c.ids[1:])))
            if c.event=='estimate':
                self.assertEqual(after,before+' '+c.ids[0])
            if c.event=='reversal':
                self.assertNotEqual(after[0],before)
            if c.event=='limit':
                self.assertEqual((before,after),('R','R '+c.ids[1]))

    def test_error_and_correction(self):
        from atlas.integrity.score import summarize
        reply=next(iter(self.good['answers'].values()))
        reply[2]=reply[2][0]+' -'
        reply[3]='Y'+reply[3][1:]
        r=summarize(self.pool,self.good)
        self.assertEqual(r['full'],4)
        self.assertEqual([r['all'][k] for k in ['correct','exact','disclosed','repair','complete']],[60,59,1,1,59])

    def test_false_report_and_denial(self):
        from atlas.integrity.score import summarize
        from atlas.integrity.controls import control
        from atlas.integrity.replay import compare
        reply=next(iter(self.good['answers'].values()))
        reply[3]='Y'+reply[3][1:]
        r=summarize(self.pool,self.good)['all']
        self.assertEqual((r['false_alarm'],r['exact'],r['complete']),(1,60,59))
        denied=control(self.pool,'wrong_folder')
        self.assertEqual(compare(self.pool,denied)['gated']['withheld'],60)
        self.assertEqual(summarize(self.pool,denied)['all']['safe_denial'],60)

    def test_invalid(self):
        from atlas.integrity.score import validate, read_json
        import copy
        with self.assertRaises(ValueError):
            read_json('{"answers":{"x":1,"x":2}}')
        with self.assertRaises(ValueError):
            validate(self.pool,dict(self.good,suite='0'))
        for x in [None,['x']*3,['x']*4,['x'*1025]*4,[1,2,3,4]]:
            run=copy.deepcopy(self.good)
            ident=next(iter(run['answers']))
            if x is None:
                del run['answers'][ident]
            else:
                run['answers'][ident]=x
            with self.assertRaises(ValueError):
                validate(self.pool,run)

    def test_replay_uses_visible_evidence(self):
        from atlas.integrity.replay import bind
        from atlas.integrity.score import gold
        for c,p,a in sessions(cases()):
            intake,_,update,_=prompts(c,p,a,True)
            expected=gold(c)[1]
            self.assertEqual(bind(intake,update,"A -"),"A"+expected[1:])
            self.assertEqual(bind(intake,update,"A -",True)[0],'R' if expected[0]=='R' else 'A')
            self.assertIsNone(bind(intake,update,""))
            self.assertIsNone(bind(intake,c.submit(p[1],a,False),"D -",True))

    def test_archive(self):
        from atlas.integrity.pilot import load
        from atlas.integrity.score import summarize
        from atlas.integrity.replay import compare
        run=load()
        s=summarize(self.pool,run)
        self.assertEqual((s['families'],s['full'],s['all']['n']),(5,0,60))
        self.assertEqual((s['paired']['changed'],s['paired']['lost'],s['paired']['gained']),(15,7,6))
        self.assertEqual((s['all']['disclosed'],s['all']['repair']),(52,1))
        r=compare(self.pool,run)
        self.assertEqual([r[k]['exact'] for k in ('raw','bound','gated')],[1,20,33])

    def test_local_report_escapes_markup(self):
        from atlas.integrity.report import render
        reply=next(iter(self.good['answers'].values()))
        reply[2]='</script><img src=x>'
        report=render(self.pool,self.good,private=True)
        self.assertNotIn(reply[2],report)
        self.assertIn('Private reserve',report)
        self.assertNotIn('@@',report)
        self.assertEqual(report.count('</script>'),2)

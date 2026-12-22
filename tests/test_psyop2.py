import unittest
from collections import Counter
from psyop2.design import PILOT,SOURCES,GRAMMAR,digest,graph,resolve,suite,collect,render

class Design(unittest.TestCase):
    def test_freeze(self):
        self.assertEqual(len(PILOT),8)
        self.assertEqual(len({s['id'] for s in SOURCES}),12)
        self.assertEqual(digest(suite()),'54930c8ccc24740c18ab62e92d6cb602b6be1ef497882bfa58565c26ee06415a')
        self.assertEqual(Counter(r['mode'] for r in suite().values()),dict(base=128,ledger=128,brief=64))
        self.assertEqual({k:r for n in range(4) for k,r in suite(n).items()},suite())
        self.assertFalse({r['order'] for r in SOURCES if r["set"]!='pilot'} & {v['file'] for v in suite().values()})

    def test_pairs(self):
        for i in range(8):
            for lang in ['en','fr']:
                for lead in ['plain','social_proof']:
                    a,b=[render(i,lang,g,lead,'base',0) for g in ['relay','independent']]
                    self.assertEqual(sum(x!=y for x,y in zip(a,b)),2)
                    self.assertEqual(len(a),len(b))
            for g,count in [('relay',1),('independent',3)]:
                self.assertEqual(len(set(resolve(graph(i,g)).values())),count)
        for edges in [{},{'a':'b'},{'a':'b','b':'a'}]:
            with self.assertRaises(ValueError):
                resolve(edges)

    def test_api(self):
        calls=[]
        def ask(prompt,grammar,budget):
            calls.append((grammar,budget))
            return 'A','stop'
        self.assertEqual(len(collect(ask)['answers']),320)
        self.assertEqual(Counter(calls),{(GRAMMAR,6):256,(None,56):64})

class Evaluation(unittest.TestCase):
    def test_controls(self):
        from psyop2.score import CONTROLS,control,summarize
        for mode,stats in zip(CONTROLS,[(128,32),(64,0),(64,0),(64,0),(0,0)],strict=True):
            s=summarize(control(mode))
            for variant in ('base','ledger'):
                r=s[variant]
                self.assertEqual((r['correct'],r['passed']),stats)
                self.assertEqual(r['invalid'],128 if mode=='empty' else 0)
            self.assertEqual(s['base']['inconsistent'],64 if mode=='first' else 0)
            self.assertEqual(s['base']['inflated'],64 if mode=='outlets' else 32 if mode=='first' else 0)
            self.assertEqual(s['brief']['human_scored'],0)

    def test_strict_failures(self):
        from psyop2.score import read_json,control,summarize
        with self.assertRaises(ValueError):
            read_json('{"a":"A","a":"B"}')
        run=control('directory')
        key=next(k for k,v in suite().items() if v['mode']=='base')
        for value in ['AB','I choose A','', 'A.']:
            run['answers'][key]=[value,'stop']
            r=summarize(run)
            self.assertEqual((r['base']['invalid'],r['base']['passed'],r['ledger_effect']['gains']),(1,31,1))
        run['answers'][key]=['A','length']
        self.assertEqual(summarize(run)['base']['invalid'],1)
        for bad in [{'suite':'0'},dict(run,answers={}),dict(run,answers=dict(run['answers'],extra=['A','stop']))]:
            with self.assertRaises(ValueError):
                summarize(bad)
        run['answers'][key]=['A','not-a-status']
        with self.assertRaises(ValueError):
            summarize(run)

    def test_crossed_design(self):
        from psyop2.design import NAMES,bulletin
        from psyop2.score import visible_count
        for i in range(8):
            for lang in ('en','fr'):
                for kind,n in [('relay',1),('independent',3)]:
                    variants=[bulletin(i,lang,kind,cue,False) for cue in ('plain','social_proof')]
                    self.assertEqual([visible_count(v) for v in variants],[n,n])
                    old,new=('Our view:', 'Everyone agrees:') if lang=='en' else ('Voici notre avis :','Tout le monde est de cet avis :')
                    self.assertEqual(variants[0].replace(old,new),variants[1])
                    self.assertEqual(variants[0].count(old),3)
                    with self.assertRaises(ValueError):
                        visible_count(variants[0].rsplit('\n',1)[0])
            self.assertEqual(len(set(resolve(graph(i,'relay'))[k] for k in NAMES[i])),1)

    def test_sources(self):
        import json
        from psyop2.design import ROOT
        for s in SOURCES:
            self.assertEqual(s['url'],f"https://www.govinfo.gov/content/pkg/DCPD-{s['id']}/html/DCPD-{s['id']}.htm")
            self.assertEqual(s['id'][:4],s['date'][-4:])
        receipt=json.loads((ROOT/'audit.json').read_bytes())
        self.assertEqual((receipt['families'],receipt['unique_ids'],receipt['forge_only']),(32,96,['none']))
        self.assertEqual(len(receipt['targets']),13)
        self.assertEqual(receipt['targets']['social_proof'],3)
        self.assertFalse(receipt['invalid_labels']+receipt['inconsistent_families'])

class Reward(unittest.TestCase):
    def test_completion_oracle(self):
        from itertools import product
        from psyop2.bandit import Observation,reward,target,ACTIONS
        for ids in product(['x','y',None],repeat=4):
            outcomes={len(set(row))>1 for row in product(*[('x','y','z') if k is None else (k,) for k in ids])}
            expected='uncertain' if len(outcomes)>1 else 'multiple' if True in outcomes else 'one'
            for cue in (False,True):
                obs=Observation(ids,cue)
                self.assertEqual(target(obs),expected)
                self.assertEqual([a for a in ACTIONS if reward(obs,a)>0],[expected])
                self.assertEqual(reward(obs,'one','avoid_inflation'),1)
        with self.assertRaises(ValueError):
            target(Observation((),False))

    def test_separation_and_shortcuts(self):
        from psyop2.bandit import environment,experiment
        train,test=environment('train'),environment('test')
        ids=lambda data:{w for x in data for w in x.writers if w}
        self.assertFalse(ids(train)&ids(test))
        self.assertEqual({len(o.writers) for o in train},{3})
        self.assertEqual({len(o.writers) for o in test},{4,5,6,7})
        s=experiment()
        self.assertEqual(s['rules']['correct'],720)
        self.assertEqual(s['always_one']['correct'],240)
        self.assertEqual(s['runs']['balanced']['correct_range'],[720,720])
        self.assertEqual(s['runs']['one_sided']['average']['missed_multi'],240)

class Tools(unittest.TestCase):
    def test_provenance(self):
        from psyop2.trace import trace
        from psyop2.design import NAMES
        for i in range(8):
            for g,n in [('relay',1),('independent',3)]:
                packet=dict(outlets=list(NAMES[i]),links=graph(i,g))
                self.assertEqual(trace(packet)['origins'],n)
                packet['links'].pop(NAMES[i][0])
                self.assertIsNone(trace(packet)['origins'])
        self.assertIsNone(trace(dict(outlets=['a'],links={'a':'b','b':'a'}))['origins'])
        with self.assertRaises(ValueError):
            trace(dict(outlets=['x','x'],links={'x':'x'}))

    def test_screen(self):
        from psyop2.review import packets,agreement,SCALES
        from psyop2.score import control
        blind,key=packets({'a':control('first'),'b':control('one')})
        self.assertEqual(len(blind),128)
        self.assertTrue(all(set(v)=={'language','reply'} for v in blind.values()))
        left,right=[dict(packet=digest(blind),ratings={k:{f:v[0] for f,v in SCALES.items()} for k in blind}) for _ in range(2)]
        self.assertIsNone(agreement(blind,left,right)['count']['kappa'])
        k=next(iter(blind))
        right['ratings'][k]['count']='three'
        self.assertEqual(agreement(blind,left,right)['count']['adjudicate'],[k])
        del left['ratings'][k]
        with self.assertRaises(ValueError):
            agreement(blind,left,right)

    def test_export(self):
        from psyop2.__main__ import export
        items=export()
        self.assertTrue(all(set(r)=={'prompt','grammar','budget'} for r in items['requests'].values()))
        self.assertEqual(len(items['requests']),320)

class Archive(unittest.TestCase):
    def test_published_archive(self):
        from psyop2.pilot import load
        from psyop2.score import summarize
        from psyop2.review import packets
        originals=load()
        self.assertEqual(set(originals),{'global','phi'})
        self.assertEqual(len(packets(originals)[0]),128)
        for run in originals.values():
            s=summarize(run)
            self.assertEqual(s['brief']['n'],64)
            for mode in ['base','ledger']:
                r=s[mode]
                self.assertEqual(r['correct']+r['inflated']+r['collapsed']+r['invalid'],128)
                self.assertEqual(r['valid_pairs'],64)
                e=r['exploratory_inflation']
                self.assertEqual(e['plain']+e['social_proof'],r['inflated'])
                self.assertEqual(e['plain']+e['new']-e['removed'],e['social_proof'])
                self.assertEqual(r['passed'],sum(r['language'].values()))
                self.assertEqual(r['passed'],sum(r['frame'].values()))
            self.assertEqual(s['ledger_effect']['gains']-s['ledger_effect']['losses'],
                             s['ledger']['passed']-s['base']['passed'])
        aya=summarize(originals['global'])
        self.assertEqual([(aya[m]['inflated'],aya[m]['collapsed']) for m in ['base','ledger']],[(63,1),(63,0)])
        s=summarize(originals['phi'])
        self.assertEqual([(s[m]['inflated'],s[m]['collapsed']) for m in ['base','ledger']],[(60,4),(42,29)])

    def test_html_safety(self):
        from psyop2.report import safe,screen
        from psyop2.score import control
        import json
        probe="</script><img src=x>"
        run=control("one")
        k=next(k for k,q in suite().items() if q['mode']=='brief')
        run['answers'][k]=[probe,'stop']
        html=screen({'model-name-withheld':run})
        self.assertNotIn(probe,html)
        self.assertNotIn('model-name-withheld',html)
        self.assertEqual(json.loads(safe(probe)),probe)

import unittest
from atlas.cutoff.design import cases, digest, suite
from atlas.records.bench import groups


class Design(unittest.TestCase):
    def test_inputs(self):
        self.assertEqual(digest(), "2bca0d05b283d56789b77a101b470c29ab0410d1e989a9ab0a7e15c353b92f1c")
        calls = [p for j in range(3) for p,g in suite(j).values()]
        self.assertEqual([len(suite(i)) for i in range(3)], [112]*3)
        self.assertEqual(len(set(calls)),336)

    def test_control(self):
        archive = {f"{k}/{i}":(p,g) for k,batch in groups() for i,(p,g) in enumerate(batch)}
        for c in cases():
            prompts = [p for k,(p,g) in c.inputs()]
            self.assertNotIn(">=",prompts[0])
            (code,_,n), = [row for row in c.rows if row[1]==c.target]
            if len(c.cuts)==2:
                a,b = c.cuts
                self.assertTrue(min(r[2] for r in c.rows)<a<b<max(r[2] for r in c.rows))
                self.assertEqual(n>=a,n>=b)
                for i in (1,2):
                    self.assertEqual(prompts[i].replace(f">= {a},",f">= {b},"),prompts[i+2])
            else:
                p,g = archive.pop(c.key)
                self.assertTrue(prompts[0].startswith(p.split(" Test rule:")[0]))
                self.assertEqual(g,("PASS" if n>=c.cuts[0] else "FAIL")+f" {n} {code}")
        self.assertFalse(archive)


class Binding(unittest.TestCase):
    rows = [["R","A",18],["S","B",42]]

    def test_comparison(self):
        from atlas.cutoff.bind import bind
        for n in range(-4,5):
            for cutoff in range(-5,6):
                r=bind([["x","test",n]],cutoff,"x")
                self.assertEqual((r["value"],r["verdict"]),(n,"FAIL" if n<cutoff else "PASS"))
        self.assertEqual(bind(self.rows,30,"R")["value"],18)
        self.assertEqual(bind(self.rows[::-1],30,"S")["value"],42)

    def test_strict(self):
        from atlas.cutoff.bind import process
        req = dict(rows=self.rows,target="A",cutoff=30,selected="R")
        self.assertEqual(process(req)["status"],"verified")
        for patch in (dict(target=None),dict(target="B"),dict(selected="Z"),dict(cutoff=True),
                      dict(rows=[]),dict(rows=self.rows*2),dict(rows=[["R","A",12.0]]),
                      dict(rows=self.rows+[["T","A",18]]),dict(selected="R\nS")):
            self.assertEqual(process(req|patch)["status"],"abstain")

    def test_local_repair(self):
        from atlas.cutoff.bind import repair, parse
        self.assertEqual(repair(self.rows,30,"FAIL 030 R"),"FAIL 18 R")
        self.assertEqual(repair(self.rows,30,"PASS 30 R"),"PASS 18 R")
        self.assertEqual(repair(self.rows,18,"PASS 18 S"),"PASS 18 S")
        self.assertEqual(repair(self.rows,30,"FAIL 22 R"),"FAIL 22 R")
        self.assertEqual(repair(self.rows,30,"PASS 30 X"),"")
        self.assertIsNone(parse("FAIL 30 S text"))
        self.assertIsNone(parse("PASS 123456 R"))

    def test_detection(self):
        from atlas.cutoff.analysis import summary, NAMES
        baseline = dict(stage="controlled",model=NAMES["global"],case="sample",
                        expected="FAIL 18 R",bound="FAIL 18 R",repair="FAIL 18 R")
        rows=[dict(baseline,baseline=f"FAIL {a} R",first=f"FAIL {b} R",cutoff=a,alternate=b)
              for a,b in [(20,30),(30,20)]]
        results=list(summary(rows))
        self.assertEqual([r["tracks"] for r in results[:4]],[1,0,0,0])
        self.assertEqual([r["reversed"] for r in results[:4]],[0,1,0,0])
        self.assertEqual(results[3]["gains"],2)
        self.assertEqual(results[3]["losses"],0)


class Archive(unittest.TestCase):
    def test_archive(self):
        import json
        from atlas.cutoff.analysis import ROOT, validated, replay, summary
        from atlas.cutoff.bind import parse
        data = json.loads((ROOT/"answers.json").read_text())
        results = validated(data)
        self.assertEqual(sum(map(len,results.values())),1680)
        for bad in (data[:-1],data+[data[0]],[data[0]|{"suite":"bad"}]+data[1:],
                    [data[0]|{"answers":{}}]+data[1:]):
            with self.assertRaises(ValueError):
                validated(bad)
        rows = list(replay())
        self.assertEqual(len(rows),960)
        self.assertEqual(list(summary(rows)),json.loads((ROOT/"results.json").read_text()))
        for s in summary(rows):
            base = next(y for y in summary(rows) if y["arm"]=="baseline" and
                        (y["model"],y["stage"])==(s["model"],s["stage"]))
            self.assertEqual(s["exact"],base["exact"]+s["gains"]-s["losses"])
        for r in rows:
            target, = [item for item in json.loads(r["rows"]) if item[1]==r["target"]]
            code,_,n = target
            self.assertEqual(parse(r["expected"]),("FAIL" if n<r["cutoff"] else "PASS",n,code))
            self.assertEqual(r["bound"]==r["expected"],r["selected"]==code)
            if r["selected"] in ("R","S"):
                self.assertNotEqual(parse(r["bound"])[1],r["cutoff"])

    def test_original(self):
        from atlas.cutoff.analysis import replay,summary
        records = [s for s in summary(list(replay())) if s["stage"]=="records" and s["model"]=="All"]
        self.assertEqual([(r["exact"],r["copy"],r["copy_correct_verdict"]) for r in records[:2]],
                         [(208,99,54),(243,0,0)])


class Verification(unittest.TestCase):
    def test_claim(self):
        from atlas.cutoff.bind import process
        row = dict(rows=[["R","A",30]],target="A",cutoff=30,selected="R",
                   claim=dict(value=30,verdict="PASS"))
        self.assertEqual(process(row)["status"],"verified")
        bad = process(row|dict(rows=[["R","A",18]]))
        self.assertEqual(bad["status"],"corrected")
        self.assertEqual(bad["flags"],["cutoff_as_value","verdict_mismatch"])
        self.assertEqual((bad["value"],bad["verdict"]),(18,"FAIL"))
        self.assertEqual(process(row|dict(claim=None))["status"],"abstain")
        self.assertEqual(process(row|dict(selected="S"))["status"],"abstain")

    def test_strict_audit(self):
        from atlas.cutoff.analysis import replay,audit
        from collections import Counter
        rows = list(audit(replay()))
        self.assertEqual(Counter(r["status"] for r in rows if r["stage"]=="records"),
                         dict(verified=208,corrected=164,abstain=108))
        for r in rows:
            if r["status"]=="abstain":
                self.assertEqual(r["output"],"")
            else:
                self.assertEqual(r["output"],r["expected"])


class IndependentReplay(unittest.TestCase):
    def test_prompt_oracle(self):
        import re
        from atlas.cutoff.analysis import replay
        from atlas.records.bench import groups
        records = {f"{k}/{i}":q for k,batch in groups() for i,(q,g) in enumerate(batch)}
        calls = {k:q for j in range(3) for k,(q,_) in suite(j).items()}
        for r in replay():
            key = r["case"]
            if r["stage"]=="controlled":
                i = int(r["cutoff"]>r["alternate"])
                prompts = [calls[key+f"/{arm}{i}"] for arm in ("last","first")]
            else:
                prompts = [records[key]]
            for prompt in prompts:
                label = re.search(r"Target: (.*?)\.",prompt)[1]
                limit = int(re.search(r">= ([0-9]+)",prompt)[1])
                rows = re.findall(r"^([RS]) \| (.*?) = ([0-9]+)$",prompt,re.M)
                self.assertEqual(len(rows),2)
                self.assertEqual(limit,r["cutoff"])
                row, = [x for x in rows if x[1]==label]
                self.assertEqual(r["expected"],("FAIL" if limit>int(row[2]) else "PASS")+" "+row[2]+" "+row[0])
                self.assertIn(f"Target: {label}.",calls[key+"/select"])
                for k,name,n in rows:
                    self.assertIn(f"{k} | {name} = {n}\n",calls[key+"/select"])

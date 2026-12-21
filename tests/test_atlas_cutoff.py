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

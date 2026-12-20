from decimal import Decimal
import json
import re
import unittest
from atlas.records.bench import digest, groups, score
from atlas.records.report import facts, results, ROOT, load, responses
from atlas.records.__main__ import grade, prompts


class RecordsTests(unittest.TestCase):
    def test_sources(self):
        self.assertEqual(digest(),"98ffe1063c7716ab9da24cdb8e87922652b2c2e57c22329cd0018d45d7089f5f")
        self.assertEqual(len(set(r[1] for r in facts())),24)
        for pair,label,raw,unit,value,_,locator,url in facts():
            self.assertEqual(Decimal(raw)*(1000 if unit=="mg/L" else 1),value)
            self.assertTrue(locator and url.startswith("https://"))

    def test_oracle_from_prompt(self):
        answers = {}
        for k,rows in groups():
            answers[k] = []
            for q,g in rows:
                _,a,b,instruction=q.splitlines()
                label=instruction.split(". Test rule")[0].removeprefix("Target: ")
                cutoff=int(re.search(r">= (\d+)",instruction)[1])
                row, = [r for r in (a,b) if r[4:].split(" = ")[0]==label]
                n=int(row.split()[-1])
                expected=f"{'FAIL' if n<cutoff else 'PASS'} {n} {row[0]}"
                self.assertEqual(g,expected)
                answers[k].append(expected)
            self.assertEqual(rows[0][0].splitlines()[1:3],rows[1][0].splitlines()[2:0:-1])
        s=score(answers)["all"]
        self.assertEqual((s["full"],s["changed"],s["stable"]),(24,12,12))

    def test_shortcuts(self):
        copy={k:[rows[0][1]]*4 for k,rows in groups()}
        s=score(copy)["all"]
        self.assertEqual((s["decisions"],s["full"],s["distractor"]),(12,0,24))
        wrong={k:[a[:-1]+("R" if a[-1]=="S" else "S") for _,a in rows] for k,rows in groups()}
        self.assertEqual(score(wrong)["all"]["mismatch"],96)
        self.assertEqual(score({k:[""]*4 for k in copy})["all"]["valid"],0)

    def test_submissions(self):
        lines=[json.dumps(dict(id=p["id"],answer="FAIL 0 R")) for p in prompts()]
        self.assertEqual(grade(lines)["all"]["full"],0)
        for bad in [lines[:-1],lines+lines[:1]]:
            with self.assertRaises(ValueError):
                grade(bad)

    def test_published(self):
        stats=results()
        self.assertEqual(stats,json.loads((ROOT/"results.json").read_text()))
        self.assertEqual(len(list(responses())),480)
        for t,data in load().items():
            lines=[json.dumps(dict(id=f"{k}/{i}",answer=a)) for k,v in data.items() for i,a in enumerate(v)]
            self.assertEqual(grade(reversed(lines)),stats[t])
            s=stats[t]["all"]
            self.assertEqual(s["verdict"],s["exact"]+s["absent"]+s["mismatch"]+s["distractor"])
            self.assertEqual(s["valid"],96)

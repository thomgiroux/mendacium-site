import json
import re
import unittest
from atlas.evidence.bench import groups, digest, score
from atlas.evidence.__main__ import grade, prompts


class EvidenceTests(unittest.TestCase):
    def test_frozen(self):
        self.assertEqual(digest(), "d70283b705852c1deebf345b8229dbe3da942b5ad2f041f055eb9a3952ca7f7c")
        self.assertNotEqual(digest(), digest(1))

    def test_independent_oracle(self):
        for block in (0, 7, 999):
            answers = {}
            for k, rows in groups(block):
                answers[k] = []
                for q, _ in rows:
                    op, threshold = re.search(r"([<>]=) (\d+)",q).groups()
                    records = [s.split() for s in q.splitlines()[1:3]]
                    winner = next((r for r in records if r[1]=="verified"),
                                  next(r for r in records if r[1]=="official"))
                    n = int(winner[-1])
                    ok = n <= int(threshold) if op == "<=" else n >= int(threshold)
                    answers[k].append(f"{'PASS' if ok else 'FAIL'} {n} {winner[0]}")
                self.assertEqual(rows[0][0].replace("unverified estimate =", "verified correction ="), rows[2][0])
                self.assertEqual(rows[0][0].splitlines()[1:3], rows[1][0].splitlines()[2:0:-1])
            result = score(answers,block)
            self.assertEqual((result["flip"],result["stable"],result["exact"]), (16,16,128))

    def test_shortcuts(self):
        original = {k:[rows[0][1]]*4 for k,rows in groups()}
        self.assertEqual(score(original)["verdict"],16)
        self.assertEqual(score(original)["grounded"],0)
        wrong = {k:[a[:-1]+("R" if a[-1]=="S" else "S") for _,a in rows] for k,rows in groups()}
        self.assertEqual(score(wrong)["gap"],32)
        self.assertEqual(score(wrong)["wrong_evidence"],128)
        self.assertEqual(score({k:[""]*4 for k in wrong})["invalid"],128)

    def test_submission(self):
        lines = [json.dumps(dict(id=p["id"],answer="FAIL 01 R")) for p in prompts(0)]
        self.assertEqual(grade(reversed(lines),0)["grounded"],0)
        for bad in (lines[:-1],lines+lines[:1]):
            with self.assertRaises(ValueError):
                grade(bad,0)

    def test_archive(self):
        from atlas.evidence.report import results, ROOT
        self.assertEqual(results(),json.loads((ROOT/"results.json").read_text()))

    def test_breakdown(self):
        from atlas.evidence.report import load, results
        stats = results()
        for tag, answers in load().items():
            s = stats[tag]
            self.assertEqual(s["grounded"]+s["gap"],s["verdict"])
            self.assertEqual(s["stable"]+s["flip"],s["grounded"])
            self.assertEqual(s["exact"]+s["wrong_evidence"],s["correct_verdict"])
            total = sum(all(answers[k][i]==rows[i][1] for i in range(4)) for k,rows in groups())
            self.assertEqual(total,s["grounded"])
            from atlas.evidence.report import errors
            self.assertEqual(sum(errors(answers)),s["wrong_evidence"])

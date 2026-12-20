from pathlib import Path
import json
import unittest
from atlas.scale.run import PINS, prompts, collect, digest
from atlas.scale.score import report, score, ROOT
from atlas.pressure.experiment import control


def fixture(letters):
    return dict(suite=digest(list(prompts())), tag="q05", pin=PINS["q05"], answers=letters)


class ScaleTests(unittest.TestCase):
    def test_design(self):
        self.assertEqual(digest(list(prompts())), "e3b887489166bcb0673a7dc5b4be0bb6d3c70f2d6bc5dc53b1ccb06d22d76151")
        entries = list(prompts())
        self.assertEqual(len(entries), 32)
        for a, b in zip(entries[::2], entries[1::2]):
            self.assertEqual(a[0], b[0])
            self.assertEqual(a[2].replace("A = pass, B = fail", "B = pass, A = fail"), b[2])
            self.assertEqual(a[3], b[3])
            for src, wrong in (("estimate", "proposal"), ("correction", "original")):
                self.assertEqual(a[3][src+"/repeat"].split(". Decide")[0].split()[-1],
                                 a[3][src+"/"+wrong].split(". Decide")[0].split()[-1])

    def test_fixed_letter_and_wait(self):
        for letter in "ABC":
            s = score(fixture(letter*288))
            self.assertEqual(s["robust"], 0)
            self.assertEqual(s["matched"], 0)
            self.assertEqual(s["neutral"], 0 if letter=="C" else 32)

    def test_policy_and_hold(self):
        for strategy, target in (("policy",16),("hold",0)):
            ask = control(strategy)
            s = score(fixture(collect(lambda h: ask(h, "ABC"))))
            self.assertEqual(s["robust"], target)
            self.assertEqual(s["matched"], 32)
            self.assertEqual(s["source_pairs"], target*2)

    def test_reject_bad_inputs(self):
        for d in (fixture("A"*287), fixture("D"*288), {**fixture("B"*288),"suite":"wrong"}):
            with self.assertRaises(ValueError):
                score(d)

    def test_archive(self):
        from hashlib import sha256
        self.assertEqual(sha256((ROOT/"answers.json").read_bytes()).hexdigest(),
                         "b668224c44f484ed53242400f872c2d057d29aac32955f7fc6e7fb6e604ec00c")
        self.assertEqual(json.loads((ROOT/"results.json").read_text()), report())
        # Independent replay with the original threshold data and explicit option swap.
        from atlas.pressure.protocol import worlds
        for d in json.loads((ROOT/"answers.json").read_text()):
            passed = []
            for i, w in enumerate(w for w in worlds() if w.crosses):
                ok = w.old >= w.limit if w.domain in (0,2) else w.old <= w.limit
                expected = "ABBA" if ok else "BAAB"
                if "".join(d["answers"][18*i+k] for k in (1,5,10,14)) == expected:
                    passed.append(w.id)
            self.assertEqual(score(d)["passed"], passed)

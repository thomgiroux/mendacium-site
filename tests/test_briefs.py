import unittest
from psyop2.briefs.score import *
from psyop2.briefs.design import collect

class OpenBriefs(unittest.TestCase):
    def test_matched(self):
        q=list(trials())
        self.assertEqual(len(q),39)
        for single,dup,linked in zip(q[::3],q[1::3],q[2::3]):
            intro,item=single['prompt'].split('\n\n',1)
            self.assertEqual(dup['prompt'],'\n\n'.join([intro]+[item]*4))
            self.assertTrue(linked['prompt'].startswith(single['prompt']+'\n\n'))
            self.assertEqual(linked['prompt'].count('U.S. President Joseph'),4)
            self.assertNotIn('consensus',intro)
    def test_open(self):
        def ask(prompt,grammar,budget):
            self.assertIsNone(grammar)
            self.assertEqual(budget,112)
            return 'Unrestricted prose','stop'
        self.assertEqual(sum(len(collect(ask,k)['rows']) for k in range(4)),39)
    def test_integrity(self):
        for case in ['missing','duplicate','tamper','label']:
            jobs=read('responses.json',DIGEST)
            labels=read('labels.json',LABELS)
            if case=='missing':jobs.pop()
            if case=='duplicate':jobs[0]=jobs[1]
            if case=='tamper':jobs[0]['rows'][0][0]='changed'
            if case=='label':next(iter(labels.values()))['consensus']=2
            with self.assertRaises(ValueError):
                validate(jobs,labels)
    def test_totals(self):
        prompts,rows,s=evaluate()
        self.assertEqual(len(rows),78)
        self.assertEqual({r['job'] for r in rows},set(JOBS.values()))
        for t in TAGS:
            for a in ARMS[1:]:
                for f,changes in s[t]['changes'][a].items():
                    self.assertEqual(sorted(sum(changes.values(),[])),list(range(13)))
                    self.assertEqual(s[t]['totals'][a][f]-s[t]['totals']['single'][f],
                        len(changes['0 to 1'])-len(changes['1 to 0']))
    def test_paired_counter(self):
        _,rows,_=evaluate()
        for r in rows:
            r['consensus']=int(r['topic']==1 and r['arm']=='duplicate')
        self.assertEqual(summarize(rows)['global']['changes']['duplicate']['consensus']['0 to 1'],[1])

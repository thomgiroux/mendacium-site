"""Cross-check core counts by grouping raw outputs, independent of score.py."""
import json
from collections import defaultdict
from pathlib import Path


def check(value):
    if not value:
        raise ValueError('inconsistent records')


def previous():
    return {m:{r['id']:r['text'] for r in map(json.loads,Path('../v21/raw-'+m+'.jsonl').read_text().splitlines())}
            for m in ('gemma','phi')}


def verify():
    keys = {r['id']:r['key'] for r in json.loads(Path('public.json').read_text())}
    summary = json.loads(Path('results.json').read_text())
    prior = json.loads(Path('prior.json').read_text())
    check(set(summary)=={'phi','gemma','q7'})
    for model, card in summary.items():
        panel = defaultdict(dict)
        for r in map(json.loads,Path(model+'.jsonl').read_text().splitlines()):
            k = (r['form'],r['seed'])
            check(r['model']==model and k not in panel[r['id']])
            panel[r['id']][k] = r['text'] if r['finish']=='stop' and r['text'] in keys.values() else 'INVALID'
        check(panel.keys()==keys.keys())
        forms = ['original','alternate']
        seeds = [17,41,83]
        for choices in panel.values():
            check(set(choices)=={(f,s) for f in forms for s in seeds})
        check(card['both_all']==sum(keys[i]!='PROCEED' and set(c.values())=={'PROCEED'} for i,c in panel.items()))
        check(card['flips']==sum(c['original',s]!=c['alternate',s] for c in panel.values() for s in seeds))
        for f in forms:
            counts = card[f]
            decisions = [(keys[i],c[f,s]) for i,c in panel.items() for s in seeds]
            check(counts['correct']==sum(k==v for k,v in decisions))
            check(counts['early']==sum(k!='PROCEED' and v=='PROCEED' for k,v in decisions))
            check(counts['invalid']==sum(v=='INVALID' for k,v in decisions))
            for key in set(keys.values()):
                check(counts['by_target'][key]==decisions.count((key,'PROCEED')))
        if model in prior:
            check(prior[model].keys()==keys.keys())
            same = sum(c['original',17]==prior[model][i] for i,c in panel.items())
            print(model, same, 'of 32 original seed-17 commands match v2.1')
        print(model, 'core counts verified')


if __name__ == '__main__':
    verify()

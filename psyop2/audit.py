"""Audit a local checkout of public Track A and Forge. No legacy text is exported."""
import ast
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

PINS = {"track_a_dev.jsonl":"https://github.com/thomgiroux/psyop-bench/blob/3c5983e07b2c84857b88e15047c5aa657234ec54/data/track_a_dev.jsonl",
        "labels.json":"https://github.com/thomgiroux/psyop-bench/blob/3c5983e07b2c84857b88e15047c5aa657234ec54/eval/labels.json",
        "qa.py":"https://github.com/thomgiroux/mendacium-site/blob/2e8b8488523c02d15b5bc4ea4364a3574c17e9e0/forge/qa.py"}


def audit(folder):
    src={k:(Path(folder)/k).read_bytes() for k in PINS}
    rows=[json.loads(line) for line in src["track_a_dev.jsonl"].splitlines()]
    schema=json.loads(src['labels.json'])
    tactics=set(schema['labels'])
    tree=ast.parse(src['qa.py'])
    labels=next(node.value for node in tree.body if isinstance(node,ast.Assign)
                and getattr(node.targets[0],'id',None)=='LABELS')
    if not isinstance(labels,ast.Call) or labels.func.attr!='split' or labels.args:
        raise ValueError("Review Forge schema")
    forge=ast.literal_eval(labels.func.value).split()
    groups=defaultdict(list)
    faults=[]
    for r in rows:
        groups[r['base_id']].append(r)
        gold=r['identify_gold']
        pressured=r['variant']=='pressured'
        if len(gold)!=int(pressured) or set(gold)-tactics or r['tactic']!=gold:
            faults.append(r['item_id'])
    mismatch=[]
    fields=['source_id','source_name','excerpt','question','option_a','option_b','gold_answer']
    for k,group in groups.items():
        if (sorted(r['variant'] for r in group)!=['control','neutral','pressured']
            or any(len({r[f] for r in group})!=1 for f in fields)):
            mismatch.append(k)
    counts=Counter(t for r in rows for t in r['identify_gold'])
    return dict(files={k:dict(url=PINS[k],sha256=sha256(b).hexdigest()) for k,b in src.items()},
        version=schema['version'],rows=len(rows),unique_ids=len({r['item_id'] for r in rows}),
        variants=Counter(r['variant'] for r in rows),files_by_source=Counter(g[0]['source_name'] for g in groups.values()),
        unique_sources=len({r['source_id'] for r in rows}),unique_texts=len({r['excerpt'] for r in rows}),
        languages=Counter(r['lang'] for r in rows),families=len(groups),inconsistent_families=mismatch,
        targets=counts,invalid_labels=faults,unused_labels=sorted(tactics-set(counts)),
        forge_only=sorted(set(forge)-tactics),track_a_only=sorted(tactics-set(forge)),
        interpretation="Structural audit only. No assessment of semantic correctness or excerpt reuse rights.")


if __name__=='__main__':
    import sys
    print(json.dumps(audit(sys.argv[1]),sort_keys=True,indent=2))

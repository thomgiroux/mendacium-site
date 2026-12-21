"""Validate each independent log against the preregistered public pilot."""
from pathlib import Path
from hashlib import sha256
from atlas.freeform.run import PINS
from .design import cases
from .protocol import fingerprint
from .score import read_json, validate

SOURCE = "https://github.com/thomgiroux/mendacium-site/actions/runs/50841553902"
DESIGN = "54b6805950774e4a63132e44b7529a45cfd76505"
JOBS = (156914782735,156914783350,156914783578,156914783362,156914783374)


def load():
    pool=cases(smoke=True)
    raw=Path(__file__).with_name("answers.json").read_bytes()
    if sha256(raw).hexdigest()!="5010410ec22c429b3699f2df63bf1d869c57eb6e5c0ae75ab31bd0897f681c49":
        raise ValueError("Changed inference archive")
    records=read_json(raw.decode())
    if len(records)!=len(pool):
        raise ValueError("Number of shards")
    answers={}
    for i,(c,record) in enumerate(zip(pool,records)):
        meta=record['shard'],record['tag'],record['sha'],record['job']
        if meta!=(str(i),'global',PINS['global'][2],JOBS[i]):
            raise ValueError("Unexpected run metadata")
        answers.update(validate([c],record))
    merged=dict(suite=fingerprint(pool),answers=answers)
    validate(pool,merged)
    return merged

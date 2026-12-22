"""Reassemble the pinned public experiment. No inference or API access."""
from hashlib import sha256
from .design import ROOT,suite,digest
from .score import read_json,validate

COMMIT='5066d6ce78930f68dd6c5a22f0361433f7a8f975'
RUN=51089247341
JOBS={'global':[157754618361,157754618295,157754618316,157754618522],
      'phi':[157754618511,157754617776,157754618800,157754618250]}
NAMES={'global':'Tiny Aya Global','phi':'Phi-4-mini-instruct'}
ARCHIVE='6fde6fb2800c4660360aee5cb57f96c849f9d86308e93bbb1076a2712dac1e9b'


def load():
    from atlas.freeform.run import PINS
    raw=(ROOT/'answers.json').read_bytes()
    if sha256(raw).hexdigest()!=ARCHIVE:
        raise ValueError('Unexpected archive digest')
    records=read_json(raw)
    outputs={}
    if len(records)!=8:
        raise ValueError('Unexpected number of inference jobs')
    for tag,jobs in JOBS.items():
        merged=dict(suite=digest(suite()),answers={})
        for i,job in enumerate(jobs):
            part,=[r for r in records if r['job']==job]
            if (part['tag'],part['shard'],part['sha'])!=(tag,str(i),PINS[tag][2]):
                raise ValueError('Inconsistent job metadata')
            merged['answers'].update(validate(part,suite(i)))
        validate(merged,suite())
        outputs[tag]=merged
    return outputs

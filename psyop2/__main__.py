"""Offline scoring, prompt export and reproduction. No network calls."""
import argparse
import json
from pathlib import Path
from .export import export
from .score import CONTROLS,control,read_json,summarize
from .pilot import load


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['pilot','export','control','grade','rl','agreement','trace'])
    p.add_argument('--file',type=Path)
    p.add_argument('--second',type=Path)
    p.add_argument('--mode',choices=CONTROLS,default='directory')
    a=p.parse_args()
    if a.task=='pilot':
        data={m:summarize(run) for m,run in load().items()}
    elif a.task=='export':
        data=export()
    elif a.task=='rl':
        from .bandit import experiment
        data=experiment()
    elif a.task=='control':
        data=control(a.mode)
    elif a.task=='grade' and a.file:
        data=summarize(read_json(a.file.read_bytes()))
    elif a.task=='trace' and a.file:
        from .trace import trace
        data=trace(read_json(a.file.read_bytes()))
    elif a.task=='agreement' and a.file and a.second:
        from .review import agreement,packets
        data=agreement(packets(load())[0],read_json(a.file.read_bytes()),read_json(a.second.read_bytes()))
    else:
        p.error("Supply --file and, for agreement, --second")
    print(json.dumps(data,ensure_ascii=False,sort_keys=True))


if __name__=='__main__':
    main()

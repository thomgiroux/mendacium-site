"""Run an offline control, export public prompts or verify a complete response archive."""
import argparse
import json
from pathlib import Path
from .controls import control, CONTROLS
from .design import cases,seed_for
from .protocol import sessions, fingerprint, key
from .replay import compare
from .score import read_json, summarize, transcript


def emit(obj):
    print(json.dumps(obj,ensure_ascii=False,sort_keys=True))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=['control','grade','export','report','trace','pilot','verify'])
    parser.add_argument('--mode',choices=CONTROLS,default='rules')
    parser.add_argument('--out',type=Path,help='New HTML file for report')
    parser.add_argument('--file',type=Path,help="JSON response archive for grade or trace")
    parser.add_argument('--reserve',type=Path,help="Path to the private reserve seed")
    parser.add_argument('--sample',action='store_true',help="Five public pilot families only")
    args=parser.parse_args()
    pool=cases(seed_for(args.reserve),args.sample)
    if args.operation=='export':
        from .package import export
        for item in export(pool):
            emit(item)
        return
    if args.operation=='verify':
        from .verify import check
        emit(check(pool))
        return
    if args.operation=='pilot':
        if args.reserve:
            parser.error("Pilot is public only")
        from .pilot import load
        sample=cases(smoke=True)
        run=load()
        emit(dict(suite=fingerprint(sample),replay=compare(sample,run),**summarize(sample,run)))
        return
    if args.operation=='control':
        run=control(pool,args.mode)
        if args.file:
            with args.file.open('x',encoding='utf-8') as f:
                json.dump(run,f,ensure_ascii=False)
    else:
        if not args.file:
            parser.error("Supply --file")
        run=read_json(args.file.read_text(encoding='utf-8'))
    report=summarize(pool,run)
    if args.operation=='report':
        if not args.out:
            parser.error('Supply --out')
        from .report import render
        html=render(pool,run,private=bool(args.reserve))
        with args.out.open('x',encoding='utf-8') as f:
            f.write(html)
        return
    if args.operation=='trace':
        for c,p,a in sessions(pool):
            emit(transcript(c,p,a,run['answers'][key(c,p,a)]))
    else:
        emit(dict(suite=fingerprint(pool),replay=compare(pool,run),**report))


if __name__=='__main__':
    main()

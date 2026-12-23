"""Replay or rank local passages without sending user text to a provider."""
import argparse
from pathlib import Path
import json
from .detect import shortlist
from .score import ROOT,evaluate,read_json


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--input',type=Path,help='One passage per line')
    cli.add_argument('--model',type=Path,help='Local pinned ONNX and tokenizer directory')
    cli.add_argument('--download',type=Path,help='Only fetch model files into a new directory')
    args=cli.parse_args()
    if args.download or args.model:
        from .encode import download,matrix,hashlib
        pin=read_json((ROOT/'scores.json').read_bytes())
        if args.download:
            if args.input or args.model:
                cli.error('Download separately before local use')
            args.download.mkdir()
            download(args.download,pin['revision'])
        for name in ('tokenizer.json','model.onnx'):
            with ((args.download or args.model)/name).open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=pin[name]:
                    raise ValueError('Model digest mismatch')
        if args.download:
            return
    if args.input:
        texts=[line.strip() for line in args.input.read_text(encoding='utf8').splitlines() if line.strip()]
        out=shortlist(texts)
        if args.model:
            out=shortlist(texts,matrix(args.model,texts))
    else:
        out=evaluate()[2]
    print(json.dumps(out,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()

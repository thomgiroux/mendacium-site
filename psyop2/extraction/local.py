"""Use a local llama.cpp server with Tiny Aya Global, with no labels."""
from .engine import extract
from ..summaries.run import local
import sys,json
if __name__=='__main__':
    for line in sys.stdin:
        print(json.dumps(list(extract(json.loads(line)['text'],local('global'))),ensure_ascii=False))

"""Publish only the aggregate pilot report."""
from pathlib import Path
if __name__=='__main__':
    root=Path(__file__).parent
    out=root.parents[1]/'.cloudflare-dist/psyop-bench'
    out.mkdir(parents=True,exist_ok=True)
    (out/'exceptionguard.html').write_bytes((root/'results.html').read_bytes())

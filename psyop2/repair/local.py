"""Batch selective correction using the same pinned local editor."""
import sys,json,hashlib,subprocess,time
from pathlib import Path
from urllib.request import urlopen
from ..summaries.run import local,PINS,URL
from .policy import correct

def main(server,path):
    with Path(path).open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=PINS['gemma'][2]:
            raise ValueError('Unexpected model file')
    proc=subprocess.Popen([server,'-m',path,'--alias','gemma','--host','127.0.0.1','--port','8732','-c','4096','-np','1','-t','4','-tb','4','--no-webui','--jinja'],stdout=sys.stderr)
    try:
        for _ in range(360):
            if proc.poll() is not None:raise RuntimeError('Server stopped')
            try:
                with urlopen(URL+'/health',timeout=2) as reply:
                    if reply.status==200:break
            except OSError:pass
            time.sleep(.25)
        else:raise TimeoutError('Model not ready')
        for line in sys.stdin:
            r=json.loads(line)
            print(json.dumps(correct(local('gemma'),r['source'],r['draft'],r['lang'],r['topic']),ensure_ascii=False),flush=True)
    finally:
        proc.terminate()
        try:proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()

if __name__=='__main__':main(*sys.argv[1:])

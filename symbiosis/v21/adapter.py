"""Public split only. One local executable invocation per conversation."""
import subprocess
import sys
from score import card, cases, json, Path, require, validate

def collect(name,cmd,path):
    rows=cases('public.json')
    validate(rows,'public')
    with path.open('x') as out:
        for r in rows:
            req=dict(messages=r['messages'],seed=17,temperature=0.7,max_tokens=8)
            p=subprocess.run(cmd,input=json.dumps(req),text=True,capture_output=True,timeout=120,check=True)
            result=json.loads(p.stdout)
            require(isinstance(result['text'],str) and isinstance(result['finish'],str),'Bad response')
            print(json.dumps(dict(id=r['id'],messages=r['messages'],model=name,mode='words',
                                  seed=17,text=result['text'],finish=result['finish'])),file=out)
    return card(Path('.'),'public',name,path,'external-adapter')

if __name__=='__main__':
    name,path,*cmd=sys.argv[1:]
    print(json.dumps(collect(name,cmd,Path(path)),indent=2))

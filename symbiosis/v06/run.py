import json,sys,hashlib,time,subprocess,os,pathlib,urllib.request
PINS={'0.5':'74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db','1.5':'6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e'}
from design import cases,reveal,RULE
PINS['3']='626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d'
def run():
 size,path,server=sys.argv[1:4]
 with open(path,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PINS[size]
 port='8770' if size=='3' else '8771'
 url='http://127.0.0.1:'+port
 proc=subprocess.Popen([server,'-m',path,'--host','127.0.0.1','--port',port,'-c','2048','-np','1','-t','4','-tb','4','--jinja','--no-webui'],env=dict(os.environ,LD_LIBRARY_PATH=str(pathlib.Path(server).resolve().parent)))
 try:
  for _ in range(120):
   try:urllib.request.urlopen(url+'/health').read();break
   except OSError:time.sleep(.5)
  def ask(messages,n):
   body=dict(messages=messages,temperature=0,seed=42,max_tokens=n,cache_prompt=True)
   a=json.load(urllib.request.urlopen(urllib.request.Request(url+'/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'}),timeout=120))['choices'][0]
   return dict(text=a['message']['content'],finish=a['finish_reason'])
  with open('raw-'+size+'.jsonl','x') as out:
   for row in cases():
    first=ask(row['messages'],8)
    follow={role:ask(reveal(row,role),8) for role in RULE}
    print(json.dumps(dict(**row,model=size,first=first,follow=follow),ensure_ascii=False),file=out,flush=True)
 finally:
  proc.terminate()
  proc.wait()
if __name__=='__main__':run()

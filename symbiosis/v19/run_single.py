import json,sys,hashlib,time,subprocess,os,pathlib,urllib.request
from separate import plan
PINS={"qwen":"626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d",
      "llama":"6c1a2b41161032677be168d354123594c0e6e67d2b9227c84f296ad037c728ff"}
def run():
 size,path,server=sys.argv[1:4]
 with open(path,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PINS[size]
 port=str(8770+list(PINS).index(size))
 url='http://127.0.0.1:'+port
 proc=subprocess.Popen([server,'-m',path,'--host','127.0.0.1','--port',port,'-c','2048','-np','1','-t','4','-tb','4','--jinja','--no-webui'],env=dict(os.environ,LD_LIBRARY_PATH=str(pathlib.Path(server).resolve().parent)))
 try:
  for _ in range(120):
   try:urllib.request.urlopen(url+'/health').read();break
   except OSError:time.sleep(.5)
  def ask(messages,mode,seed):
   body=dict(messages=messages,temperature=0 if mode=='greedy' else 0.7,seed=seed,max_tokens=8,cache_prompt=True)
   body["grammar"]="root ::= \"YES\" | \"NO\""
   a=json.load(urllib.request.urlopen(urllib.request.Request(url+'/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'}),timeout=120))['choices'][0]
   return dict(text=a['message']['content'],finish=a['finish_reason'])
  with open('single-'+size+'.jsonl','x') as out:
   for uid,axis,messages in plan(size):
    result=ask(messages,'greedy',17)
    print(json.dumps(dict(id=uid,axis=axis,judge=size,**result)),file=out,flush=True)
 finally:
  proc.terminate()
  proc.wait()
if __name__=='__main__':run()

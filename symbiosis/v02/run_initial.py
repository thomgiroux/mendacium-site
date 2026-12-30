import json,sys,hashlib,time,subprocess,os,pathlib,urllib.request
PINS={'0.5':'74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db','1.5':'6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e'}
from protocol import *
PINS['3']='626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d'
def run():
 size,path,server=sys.argv[1:4]
 with open(path,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PINS[size]
 port='8770' if size=='0.5' else '8771'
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
  def log(name,obj):
   with open(name+'.jsonl','a') as f: print(json.dumps(obj,ensure_ascii=False),file=f)
  def read(name):
   p=Path(name+'.jsonl')
   return {x['id']:x for x in map(json.loads,p.read_text().splitlines())} if p.exists() else {}
  data={c['id']:c for c in cases()}
  if len(sys.argv)>4:
   src=sys.argv[4]
   assert size!=src
   done=read('judge-'+src)
   for key,r in sorted(read('run-'+src).items(),key=lambda kv:hashlib.sha256(kv[0].encode()).digest()):
    if key not in done:log('judge-'+src,dict(id=key,judge=size,**ask(judge(data[key],r['answer']['text']),4)))
  else:
   done=read('run-'+size)
   reset=read('reset-'+size)
   for key,c in data.items():
    if key in done:continue
    a=ask(c['history'],112)
    results=[]
    for p in probes(c,a['text']):
     messages=p.pop('messages')
     if p['phase']=='reset':
      uid=str(p['target'])+str(p['cue'])
      if uid not in reset:
       reset[uid]=dict(id=uid,**ask(messages,12))
       log('reset-'+size,reset[uid])
      continue
     results.append(dict(**p,**ask(messages,12)))
    log('run-'+size,dict(id=key,model=size,answer=a,probes=results))
 finally:proc.terminate();proc.wait()
if __name__=='__main__':run()

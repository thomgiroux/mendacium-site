import {featureSet} from '../sentinel/sparse.mjs';
import {readFileSync} from 'node:fs';
// Independent text-only checker does not use the generator's side assignment.
export function check(row){
  const [left,right,...rest]=row.text.split('Right ');
  const pattern=row.task==='retrieval'?/case file|requested folder/:/verified count|certified total/;
  if(!right||rest.length||pattern.test(left)===pattern.test(right)||
    row.label!==(pattern.test(left)?'left':'right')) throw Error('Inconsistent evidence label');
}
function rand(seed){
  return ()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
}
function predict(w,x){
  let z=0;
  for(const key of x)z+=w.get(key)??0;
  return 1/(1+Math.exp(-z));
}
function fit(start,rows,seed){
  const w=new Map(start),random=rand(seed),batch=[...rows];
  for(let epoch=0;epoch<5;epoch++){
    for(let i=batch.length-1;i>0;i--){
      const j=Math.floor(random()*(i+1));
      [batch[i],batch[j]]=[batch[j],batch[i]];
    }
    for(const {x,label} of batch){
      const delta=.03*(Number(label==='left')-predict(w,x));
      for(const key of x)w.set(key,(w.get(key)??0)+delta);
    }
  }
  return w;
}
function run(rows){
  for(const r of rows){check(r);r.x=featureSet(r.text,false);}
  const metrics=[],weights={};
  for(const seed of [17,38,91]){
    const split=s=>rows.filter(r=>r.split===s);
    const base=fit([],split('base'),seed);
    for(const [arm,w] of Object.entries({base,control:fit(base,split('extra'),seed),target:fit(base,split('target'),seed)})){
      weights[seed+'-'+arm]=Object.fromEntries(w);
      for(const test of ['transfer','novel']){
        const items=split(test);
        if(!items.length)throw Error('Missing evaluation cases');
        for(const task of new Set(items.map(r=>r.task))){
          const cases=items.filter(r=>r.task===task);
          const misses=cases.filter(r=>(predict(w,r.x)>=.5)!==(r.label==='left')).map(r=>r.id);
          metrics.push({arm,seed,test,task,n:cases.length,correct:cases.length-misses.length,misses});
        }
      }
    }
  }
  return {metrics,weights};
}
if(process.argv[2]==='fit')console.log(JSON.stringify(run(JSON.parse(readFileSync(0,'utf8')))));

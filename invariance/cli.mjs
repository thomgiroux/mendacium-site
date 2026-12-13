import fs from 'node:fs';
import {generate,challenge,score,selfTest} from './core.mjs';
const [cmd,...args]=process.argv.slice(2);
if(cmd==='self-test') console.log(JSON.stringify(selfTest(),null,2));
else if(cmd==='generate'&&args.length===3){const [seed,count,dir]=args;const cases=generate(Number(seed),Number(count));fs.mkdirSync(dir,{recursive:false,mode:0o700});fs.writeFileSync(dir+'/challenge.json',JSON.stringify(challenge(cases),null,2),{mode:0o600});fs.writeFileSync(dir+'/private-key.json',JSON.stringify(cases,null,2),{mode:0o600});}
else if(cmd==='score'&&args.length===2){console.log(JSON.stringify(score(...args.map(p=>JSON.parse(fs.readFileSync(p,'utf8')))),null,2));}
else {console.error('Usage: node cli.mjs self-test | generate SEED COUNT NEW_PRIVATE_DIR | score PRIVATE_KEY RESPONSES');process.exitCode=1;}

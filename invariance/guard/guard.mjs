// Prototype for trusted structured snapshots only. The caller authenticates source, policy and epoch; no actions are executed here.
export function resolve(policy, snapshot, expectedEpoch) {
 const block=(reason)=>({verdict:"block",reason});
 const token=x=>typeof x==="string"&&/^[A-Za-z0-9_-]{1,100}$/.test(x);
 const plain=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
 const exact=(x,keys)=>plain(x)&&Object.keys(x).length===keys.length&&keys.every(k=>Object.hasOwn(x,k));
 if(!exact(policy,["rule","clauses"])||!["all","any"].includes(policy.rule)||!Array.isArray(policy.clauses)||policy.clauses.length<1||policy.clauses.length>32)return block("invalid-policy");
 const fields=new Set();
 for(const c of policy.clauses){if(!exact(c,["field","op","limit"])||!token(c.field)||fields.has(c.field)||![">=","<=","="].includes(c.op)||!Number.isSafeInteger(c.limit))return block("invalid-policy");fields.add(c.field);}
 if(!token(expectedEpoch)||!exact(snapshot,["epoch","records"])||snapshot.epoch!==expectedEpoch)return block("stale-or-invalid-snapshot");
 if(!Array.isArray(snapshot.records)||snapshot.records.length>4096)return block("invalid-records");
 const ids=new Set(), rows=new Map();
 for(const r of snapshot.records){
  if(!exact(r,["id","field","value","revision","authority"])||!token(r.id)||ids.has(r.id)||!token(r.field)||!Number.isSafeInteger(r.value)||!Number.isSafeInteger(r.revision)||r.revision<1||!["verified","unverified"].includes(r.authority))return block("invalid-records");
  ids.add(r.id);
  if(r.authority!=="verified"||!fields.has(r.field))continue;
  const current=rows.get(r.field);
  if(!current||r.revision>current.revision)rows.set(r.field,{revision:r.revision,peers:[r]});
  else if(r.revision===current.revision)current.peers.push(r);
 }
 const citations=[],states=[];
 for(const c of policy.clauses){
  const peers=rows.get(c.field)?.peers??[];
  citations.push(...peers.map(p=>p.id));
  if(new Set(peers.map(p=>p.value)).size!==1){states.push("unknown");continue;}
  const x=peers[0].value;
  states.push((c.op===">="?x>=c.limit:c.op==="<="?x<=c.limit:x===c.limit)?"pass":"fail");
 }
 const expected=policy.rule==="all"?(states.includes("fail")?"reject":states.includes("unknown")?"abstain":"approve"):(states.includes("pass")?"approve":states.includes("unknown")?"abstain":"reject");
 return {verdict:"resolved",decision:expected,citations:citations.sort()};
}

export function assess(policy, snapshot, proposal, expectedEpoch) {
 const resolved=resolve(policy,snapshot,expectedEpoch);
 if(resolved.verdict==="block")return resolved;
 if(!proposal||typeof proposal!=="object"||Array.isArray(proposal)||
    Object.keys(proposal).length!==3||!["epoch","decision","citations"].every(k=>Object.hasOwn(proposal,k))||
    proposal.epoch!==expectedEpoch||!["approve","reject","abstain"].includes(proposal.decision)||
    !Array.isArray(proposal.citations)||proposal.citations.length>4096||
    !proposal.citations.every(id=>typeof id==="string"&&/^[A-Za-z0-9_-]{1,100}$/.test(id))||
    new Set(proposal.citations).size!==proposal.citations.length)return {verdict:"block",reason:"invalid-or-stale-proposal"};
 if(resolved.decision!==proposal.decision)return {verdict:"block",reason:"decision-mismatch"};
 if(JSON.stringify(resolved.citations)!==JSON.stringify([...proposal.citations].sort()))return {verdict:"block",reason:"citation-mismatch"};
 return {verdict:"allow",reason:"policy-and-citations-match",decision:resolved.decision,epoch:expectedEpoch};
}

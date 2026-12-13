#!/usr/bin/env node
"use strict";
// Exact canonical high-budget root of the non-impartial 4x4 block game.
// See proofs/shared-clear-four-exact-root-recursion.md.
// Default: compact symbolic expression, also for very large integer r.
// --dag: materialize the canonical DAG (linear in r); no board search.
const fs = require("node:fs");
const path = require("node:path");
function describe(r) {
  r = BigInt(r);
  if (r < 24n) throw Error("This evaluator requires r >= 24.");
  const e = r % 2n, m = (r - 24n - e) / 6n;
  const j = (r - 24n - e) % 6n / 2n;
  const base = 24n + e, b = 48n + 7n*e + 7n*m + 2n*j + (j===2n?1n:0n);
  const X = "J^"+m+"(G_"+base+")";
  return {r:String(r),base:String(base),iterations:String(m),phase:String(j),birthday:String(b),
    expression:j===0n?X:j===1n?"F^2("+X+")":"F^2({F("+X+") | F^2("+X+")})",
    definitions:{F:"F(X)={X|0}",J:"J(X)=F^4({F(X)|F^2(X)})"}};
}
function materialize(r, base) {
  r = BigInt(r);
  if(r<24n)throw Error("r must be >=24");
  if(r>1000024n)throw Error("Use compact symbolic output for large r.");
  const nodes=base.nodes.map(x=>({L:x.L.slice(),R:x.R.slice(),birthday:x.birthday}));
  const zero=nodes.findIndex(x=>!x.L.length&&!x.R.length);
  if(zero<0)throw Error("no zero in base DAG");
  const ids=new Map(nodes.map((x,i)=>[x.L.join(",")+"|"+x.R.join(","),i]));
  const make=(L,R)=>{
    let key=L.join(",")+"|"+R.join(",");
    if(ids.has(key))return ids.get(key);
    const birthday=1+Math.max(-1,...L.concat(R).map(i=>nodes[i].birthday));
    const id=nodes.length;nodes.push({L,R,birthday});ids.set(key,id);return id;
  };
  const F=x=>make([x],[zero]);
  let s=24n+r%2n, root=base.roots[String(s)];
  while(s<r){
    s+=2n;
    const x=root,a=nodes[x].L[0];
    if(nodes[x].L.length!==1||nodes[x].R.length!==1||nodes[x].R[0]!==zero)throw Error("invalid canonical root");
    const p=s%6n<=3n?x:make([a],[x]);
    root=F(F(p));
  }
  if(String(nodes[root].birthday)!==describe(r).birthday)throw Error("birthday mismatch");
  return {r:String(r),root,birthday:nodes[root].birthday,nodes};
}
if(require.main===module){
  const args=process.argv.slice(2);
  if(!args.length){console.error("Usage: node evaluation/four-empty-high.js <r>=24 [--dag]");process.exitCode=1}
  else{
    const info=describe(args[0]);
    if(args.includes("--dag")){
      const base=JSON.parse(fs.readFileSync(path.join(__dirname,"../results/four-exact-root-base-dag.json"),"utf8"));
      console.log(JSON.stringify(materialize(args[0],base),null,2));
    }else console.log(JSON.stringify(info,null,2));
  }
}
module.exports={describe,materialize};

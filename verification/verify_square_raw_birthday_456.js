function verify(){
 const results=[];
 for(const n of [4,5,6]){
  const low=h=>(1<<h)-1,top=x=>x?32-Math.clz32(x):0,pc=x=>{let p=0;while(x){p++;x&=x-1}return p},mass=b=>b.reduce((a,x)=>a+pc(x),0),key=b=>b.join(",");
  function clear(b){let d=b.map(x=>{let y=x&(x>>1)&(x>>2)&(x>>3);return y|y<<1|y<<2|y<<3});for(let i=0;i+3<n;i++){let y=b[i]&b[i+1]&b[i+2]&b[i+3];for(let j=i;j<i+4;j++)d[j]|=y}if(!d.some(Boolean))return null;return b.map((x,i)=>low(pc(x&~d[i])))}
  function moves(b){let a=[];for(let [s,w,d] of [["V",1,3],["H",3,1],["S",2,2]])for(let i=0;i+w<=n;i++){let y=Math.max(...b.slice(i,i+w).map(top));if(y+d>n)continue;let c=b.slice();for(let j=i;j<i+w;j++)c[j]|=low(d)<<y;let seq=[c],p;while(p=clear(c))seq.push(c=p);a.push({s,i,seq})}return a}
  const C=[];for(let j=0;j<4**n;j++){let b=Array.from({length:n},(_,i)=>low((j>>(2*i))&3));if(!clear(b))C.push(b)}
  const nodes=new Map();function visit(b){let k=key(b);if(nodes.has(k))return;let node={b,m:mass(b),s:Infinity,edges:moves(b)};nodes.set(k,node);for(let a of node.edges)if(a.seq.length===1)visit(a.seq[0])}
  C.forEach(b=>{visit(b);nodes.get(key(b)).s=0});
  let sorted=[...nodes.values()].sort((a,b)=>a.m-b.m);
  let events=0,firstEvents=0,twoEvents=0,maxNet1=0,maxNet2=0,tight=0;
  for(let B of sorted){if(!Number.isFinite(B.s))throw Error("no compact ancestor");for(let a of B.edges){let s=B.s+(a.s==="S"?1:0);if(a.seq.length===1){let c=nodes.get(key(a.seq[0]));c.s=Math.min(c.s,s);continue}let net1=mass(a.seq[0])-mass(a.seq[1])-s;if(net1>3*n)throw Error("first "+JSON.stringify({n,B,a,net1}));maxNet1=Math.max(maxNet1,net1);tight+=+(net1===3*n);firstEvents++;events++;
   if(a.seq.length===3){let net2=mass(a.seq[0])-mass(a.seq[2])-s;if(net2>6*n)throw Error("double");maxNet2=Math.max(maxNet2,net2);twoEvents++;events++}
   if(a.seq.length>3)throw Error("third");
  }}
  let zeroMemo=new Map();function zero(t){let k=t.join(",");if(zeroMemo.has(k))return zeroMemo.get(k);let v=0;for(let [w,d] of [[1,3],[3,1],[2,2]])for(let i=0;i+w<=n;i++){let y=Math.max(...t.slice(i,i+w));if(y+d>n)continue;let u=t.slice();for(let j=i;j<i+w;j++)u[j]=y+d;v=Math.max(v,1+zero(u))}zeroMemo.set(k,v);return v}
  sorted.reverse();let layers=[new Map()];const root=Array(n).fill(0),rmax=n===6?8:15;let vals=[zero(root)];
  for(let r=1;r<=rmax;r++){let L=new Map();for(let B of sorted){let v=0;for(let a of B.edges){let e=Math.min(r,a.seq.length-1),t=r-e,c=a.seq[e];let u=t===0?zero(c.map(top)):e===0?L.get(key(c)):layers[t].get(key(c));if(u===undefined)throw Error("dependency");v=Math.max(v,u+1)}if(v>n*r+Math.floor((n*n-B.m+ (B.s===0?0:3))/3)&&B.s===0)throw Error("compact bound");L.set(key(B.b),v)}layers.push(L);vals.push(L.get(key(root)))}
  let expected=vals.map((_,r)=>n*r+Math.floor(n*n/3));if(vals.join()!==expected.join())throw Error("raw birthday "+n);
  // Explicit lower-bound witness: n vertical pieces, leaving a gap that breaks every run of four.
  let order=n===4?[0,1,2,3]:n===5?[0,1,2,4,3]:[0,1,2,4,5,3],B=root.slice();for(let k=0;k<n;k++){let a=moves(B).find(m=>m.s==="V"&&m.i===order[k]);if(!a||a.seq.length!==(k===n-1?2:1))throw Error("cycle");B=a.seq.at(-1)}if(mass(B))throw Error("cycle not reset");
  results.push({n,compact:C.length,stableClosure:nodes.size,firstEvents,twoEvents,events,maxNet1,maxNet2,tight,rawBirthdays:vals,zeroStates:zeroMemo.size})
 }
 return results;
}
console.log(JSON.stringify(verify(),null,2));

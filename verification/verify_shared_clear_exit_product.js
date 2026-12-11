function verify(){
 const low=n=>2**n-1,top=x=>x?32-Math.clz32(x):0,pc=x=>{let n=0;while(x){x&=x-1;n++}return n};
 function marks(b,h){let m=b.map(v=>{let z=0;for(let y=0;y+4<=h;y++)if((v&(15<<y))===(15<<y))z|=15<<y;return z});for(let i=0;i+4<=b.length;i++){let q=b[i]&b[i+1]&b[i+2]&b[i+3];for(let j=i;j<i+4;j++)m[j]|=q}return m}
 function moves(b,h,t){let a=[];for(const [k,d] of t?[[3,1],[2,2]]:[[1,3],[2,2]])for(let i=0;i+k<=b.length;i++){let y=Math.max(...b.slice(i,i+k).map(top));if(y+d<=h)a.push({i,k,d,y})}return a}
 function play(b,m){let a=b.slice();for(let j=m.i;j<m.i+m.k;j++)a[j]|=low(m.d)<<m.y;return a}
 function graph(b,h){let fs=[moves(b,h,0),moves(b,h,1)],U=b.map(()=>false);for(let m of fs.flat())for(let j=m.i;j<m.i+m.k;j++)U[j]=true;let P=b.map((v,i)=>U[i]?v|(low(h)^low(top(v))):v);
 let adj=b.map(()=>new Set());function clique(a){for(let i of a)for(let j of a)adj[i].add(j)}
 for(let m of fs.flat())clique(Array.from({length:m.k},(_,j)=>m.i+j));
 let windows=[];for(let i=0;i+4<=b.length;i++)if(P[i]&P[i+1]&P[i+2]&P[i+3]){let a=[i,i+1,i+2,i+3].filter(j=>U[j]);if(a.length){clique(a);windows.push({i,a})}}
 let labels=b.map(()=>-1),C=[];for(let i=0;i<b.length;i++)if(U[i]&&labels[i]<0){let c=[i],n=C.length;labels[i]=n;for(let j=0;j<c.length;j++)for(let k of adj[c[j]])if(labels[k]<0){labels[k]=n;c.push(k)}C.push(c.sort((a,b)=>a-b))}
 return {fs,U,labels,C,windows};
 }
 let seed=17382;function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n}
 let boards=0,multi=0,triple=0,comparisons=0,associations=0,projection=0,totalForms=0,events=0,distinct=new Set();
 for(let trial=0;trial<12000&&boards<260;trial++){
  let h=5+rand(8),w=5+rand(7),b=Array.from({length:w},()=>rand(2**h));
  if(trial%2===0){w=9;let active=[0,4,8];b=Array.from({length:w},(_,i)=>active.includes(i)?(rand(3)===0?0:2**(h-4)):2**(h-1)|(rand(2**(h-3))));}
  if(marks(b,h).some(Boolean))continue;let g=graph(b,h);let cap=b.reduce((s,v)=>s+h-top(v),0);if(!g.C.length||cap>22||g.C.length===1&&trial%7!==0)continue;let key=[h,...b].join();if(distinct.has(key))continue;distinct.add(key);boards++;if(g.C.length>1)multi++;if(g.C.length>2)triple++;
  // canonical labelled forms: live pairs sorted by global column; options are node or event IDs.
  const nodes=[],nid=new Map(),ev=[],eid=new Map();
  const merge=(a,b)=>[...a,...b].sort((x,y)=>x[0]-y[0]);
  function event(v,p){v=merge(v,[]);p=merge(p,[]);let k=JSON.stringify([v,p]);if(!eid.has(k)){eid.set(k,ev.length);ev.push({v,p})}return -1-eid.get(k)}
  function node(v,L,R){v=merge(v,[]);L=[...new Set(L)].sort((a,b)=>a-b);R=[...new Set(R)].sort((a,b)=>a-b);let k=JSON.stringify([v,L,R]);if(!nid.has(k)){nid.set(k,nodes.length);nodes.push({v,O:[L,R]})}return nid.get(k)}
  const C=g.C.flat().sort((a,b)=>a-b), frozen=b.map((_,i)=>i).filter(i=>!g.U[i]);
  const localMemo=new Map(),directMemo=new Map(),productMemo=new Map(),projMemo=new Map();
  const clamp=(x,mode)=>mode?Math.min(x,4):x;
  function loc(a,j,mode){let k=[mode,j,...a].join();if(localMemo.has(k))return localMemo.get(k);let B=b.slice();g.C[j].forEach((x,i)=>B[x]=a[i]);let v=g.C[j].map(x=>[x,clamp(pc(B[x]),mode)]),O=[[],[]];
   for(let t=0;t<2;t++)for(let m of moves(B,h,t))if(g.labels[m.i]===j){let E=play(B,m),M=marks(E,h);
    if(M.some(Boolean)){let out=g.C[j].map(x=>[x,clamp(pc(E[x]&~M[x]),mode)]),patch=frozen.filter(x=>M[x]&&clamp(pc(E[x]&~M[x]),mode)!==clamp(pc(b[x]),mode)).map(x=>[x,clamp(pc(E[x]&~M[x]),mode)]);O[t].push(event(out,patch))}
    else O[t].push(loc(g.C[j].map(x=>E[x]),j,mode))}
   let id=node(v,...O);localMemo.set(k,id);return id}
  function direct(B,mode){let k=[mode,...B].join();if(directMemo.has(k))return directMemo.get(k);let O=[[],[]];for(let t=0;t<2;t++)for(let m of moves(B,h,t)){let E=play(B,m),M=marks(E,h);if(M.some(Boolean)){let out=C.map(x=>[x,clamp(pc(E[x]&~M[x]),mode)]),p=frozen.filter(x=>clamp(pc(E[x]&~M[x]),mode)!==clamp(pc(b[x]),mode)).map(x=>[x,clamp(pc(E[x]&~M[x]),mode)]);O[t].push(event(out,p));events++}else O[t].push(direct(E,mode))}
   let id=node(C.map(x=>[x,clamp(pc(B[x]),mode)]),...O);directMemo.set(k,id);return id}
  function prod(a,b){if(a>b)return prod(b,a);let k=[a,b].join();if(productMemo.has(k))return productMemo.get(k);let A=nodes[a],B=nodes[b],O=[[],[]];for(let t=0;t<2;t++){for(let x of A.O[t])O[t].push(x>=0?prod(x,b):event(merge(ev[-1-x].v,B.v),ev[-1-x].p));for(let x of B.O[t])O[t].push(x>=0?prod(a,x):event(merge(A.v,ev[-1-x].v),ev[-1-x].p))}let v=node(merge(A.v,B.v),...O);productMemo.set(k,v);return v}
  function project(id){if(projMemo.has(id))return projMemo.get(id);let A=nodes[id],v=A.v.map(([x,n])=>[x,clamp(n,1)]),O=A.O.map(xs=>xs.map(x=>{if(x>=0)return project(x);let E=ev[-1-x];return event(E.v.map(([j,n])=>[j,clamp(n,1)]),E.p.map(([j,n])=>[j,clamp(n,1)]).filter(([j,n])=>n!==clamp(pc(b[j]),1)))}));let z=node(v,...O);projMemo.set(id,z);return z}
  let roots=[];
  for(let mode=0;mode<2;mode++){let L=g.C.map((c,j)=>loc(c.map(i=>b[i]),j,mode)),a=L.reduce((x,y)=>prod(x,y),node([],[],[])),d=direct(b,mode);if(a!==d)throw Error("product "+[h,b,mode]);comparisons++;roots.push(a);
   if(L.length>=3){let r=L.reduceRight((x,y)=>prod(y,x),node([],[],[]));if(r!==a||prod(prod(L[0],L[1]),L[2])!==prod(L[0],prod(L[1],L[2])))throw Error("assoc");associations+=2}
  }
  if(project(roots[0])!==roots[1])throw Error("projection");projection++;totalForms+=nodes.length+ev.length;
 }
 if(boards<100||multi<50||triple<10)throw Error("sample "+[boards,multi,triple]);
 return {boards,multi,triple,comparisons,associations,projection,totalForms,events}
}
console.log(JSON.stringify(verify()));

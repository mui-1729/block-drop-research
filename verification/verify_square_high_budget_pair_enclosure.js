function verify(){
 let results=[];
 for(let n of [4,5]){
  const top=x=>x?32-Math.clz32(x):0,low=h=>(1<<h)-1,pc=x=>{let p=0;while(x){p++;x&=x-1}return p};
  function clear(b){let d=b.map(x=>{let y=x&(x>>1)&(x>>2)&(x>>3);return y|y<<1|y<<2|y<<3});for(let i=0;i+3<n;i++){let y=b[i]&b[i+1]&b[i+2]&b[i+3];for(let j=i;j<i+4;j++)d[j]|=y}return d.some(Boolean)?b.map((x,i)=>low(pc(x&~d[i]))):null}
  const canon=b=>b.join()<=b.slice().reverse().join()?b:b.slice().reverse();
  const movesMem=new Map();
  function moves(b){let key=b.join();if(movesMem.has(key))return movesMem.get(key);let out=[[],[]];for(let [t,w,d] of [[0,1,3],[1,3,1],[2,2,2]])for(let i=0;i+w<=n;i++){let y=Math.max(...b.slice(i,i+w).map(top));if(y+d>n)continue;let c=b.slice();for(let j=i;j<i+w;j++)c[j]|=low(d)<<y;let seq=[c],p;while(p=clear(c))seq.push(c=p);if(t!==1)out[0].push(seq);if(t!==0)out[1].push(seq)}movesMem.set(key,out);return out}
  const inc=a=>a===-1?-1:a+1;
  function solve(A0,A1,B0,B1){let X=A0===-1||B1===-1?A0:B0===-1?Math.max(A0,Math.min(B1+1,A1+2)):Math.max(A0,Math.min(B1+1,Math.max(A1+2,B0+3)));let Z=Math.min(B0,X+1),Y=Math.max(A1,inc(Z)),W=Math.min(B1,X,Y+1);return [X,Y,Z,W]}
  const mem=new Map(),rev=+(n===4);
  function profile(b,r){if(!r)b=b.map(x=>low(top(x)));b=canon(b);let k=b.join()+":"+r;if(mem.has(k))return mem.get(k);let opts=moves(b),L=opts[rev].map(seq=>{let d=Math.min(r,seq.length-1);return profile(seq[d],r-d)}),R=opts[1-rev].map(seq=>{let d=Math.min(r,seq.length-1);return profile(seq[d],r-d)});let a=-1,c=Infinity,ans=[];for(let j=0;j<3;j++){let A0=a,A1=a,B0=c,B1=c;for(let t of L){A0=Math.max(A0,t[4*j+2]);A1=Math.max(A1,t[4*j+3])}for(let t of R){B0=Math.min(B0,t[4*j]);B1=Math.min(B1,t[4*j+1])}let q=solve(A0,A1,B0,B1);ans.push(...q);a=Math.max(a,q[2],q[3]);c=Math.min(c,q[0],q[1])}mem.set(k,ans);return ans}
  const C=[];for(let j=0;j<4**n;j++){let b=Array.from({length:n},(_,i)=>low((j>>(2*i))&3));if(!clear(b)&&b.join()===canon(b).join())C.push(b)}
  const roots=[],rmax=n===4?42:60,start=n===4?15:36;let checks=0,tailChecks=0,uniformChecks=0;
  for(let r=0;r<=rmax;r++){
   let min=Infinity;for(let b of C){let t=profile(b,r);min=Math.min(min,...t);if(r>=(n===4?8:7)){for(let j=0;j<4;j++){if(t[j+4]!==t[j+8])throw Error("tail");tailChecks++}if(t[4]!==t[5]||t[6]!==t[7])throw Error("tail parity")}}
   let want=n===4?(r<15?-1:r-12):(r<6?-1:r-5-Math.floor((r-4)/6));
   if(min!==want)throw Error("uniform "+n+":"+r+":"+min+":"+want);uniformChecks++;
   if(r<start)continue;
   let a,kind=-1;if(n===4)a=r-9;else{let s=r-36,t=s%12;a=29+5*Math.floor(s/6)+Math.max(0,s%6-1);if([1,8].includes(t))kind=0;else if([2,7].includes(t))kind=1}
   let wantRoot=kind===0?[a+1,a+2,a+1,a]:kind===1?[a+2,a+1,a,a+1]:[a+1,a+1,a,a],t=profile(Array(n).fill(0),r),expected=[...wantRoot,...[a+1,a+1,a,a],...[a+1,a+1,a,a]];
   if(t.join()!==expected.join())throw Error("root "+n+":"+r+":"+t+" "+expected);checks+=12;
   roots.push({r,a,kind});
  }
  function l(x,k){return x.a+(x.kind===k?1:0)}function u(x,k){return x.a+2+(x.kind>=0&&1-x.kind===k?1:0)}
  function eps(x,y,k){return +(x.kind>=0&&(y.kind<0||(x.kind^k)!==1-y.kind))}
  let boundsChecks=0,gapChecks=0,adjChecks=0;
  for(let j=0;j<roots.length;j++)for(let i=0;i<=j;i++){let x=roots[j],y=roots[i];for(let k=0;k<16;k++){
   let lo=-Infinity,hi=Infinity;for(let z=0;z<32;z++){lo=Math.max(lo,l(x,z)-u(y,z^k));hi=Math.min(hi,u(x,z)-l(y,z^k))}
   if(lo!==x.a-y.a-2+eps(x,y,k)||hi!==x.a-y.a+2-eps(y,x,k))throw Error("xor");boundsChecks++;
   if(x.r-y.r>=2){if(lo<0)throw Error("gap");gapChecks++}
  }if(x.r-y.r===1){let tx=profile(Array(n).fill(0),x.r),ty=profile(Array(n).fill(0),y.r);if(tx.some((v,k)=>v<ty[k])||tx.every((v,k)=>v===ty[k]))throw Error("adj profile");adjChecks++}}
  results.push({n,C:C.length,rawStates:mem.size,moveBoards:movesMem.size,uniformChecks,tailChecks,rootChecks:checks,boundsChecks,gapChecks,adjChecks,firstRoot:roots[0],lastRoot:roots.at(-1)})
 }
 return results;
}
console.log(JSON.stringify(verify(),null,2));

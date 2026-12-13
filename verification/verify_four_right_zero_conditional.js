function verify(){
 let results=[];
 for(let n of [4]){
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

 const D=new Map();function visit(b){b=canon(b);let k=b.join();if(D.has(k))return;D.set(k,b);for(let seq of moves(b).flat())if(seq.length===1)visit(seq[0])}C.forEach(visit);
 const boards=[...D.values()],N=boards.length;
 const t=(b,r)=>profile(b,r).slice(0,4),finite=x=>x!==Infinity;
 const eq=(a,b)=>a[0]===b[0]&&a[1]===b[1],constant=x=>[x,0],add=(x,c)=>[x[0]+c,x[1]],same=(x,a)=>eq(x,constant(a));
 function extremum(a,b,sgn){if(eq(a,b))return a;if(a[0]===Infinity)return sgn===1?a:b;if(b[0]===Infinity)return sgn===1?b:a;let aa=sgn*(a[0]-b[0]),ss=sgn*(a[1]-b[1]);if(aa>=0&&ss>=0)return a;if(aa<=0&&ss<=0)return b;throw Error("crossing "+[a,b])}
 const mx=(...v)=>v.reduce((a,b)=>extremum(a,b,1)),mn=(...v)=>v.reduce((a,b)=>extremum(a,b,-1));
 function sol(A0,A1,B0,B1){let X=same(A0,-1)||same(B1,-1)?A0:same(B0,-1)?mx(A0,mn(add(B1,1),add(A1,2))):mx(A0,mn(add(B1,1),mx(add(A1,2),add(B0,3))));let Z=mn(B0,add(X,1)),Y=mx(A1,same(Z,-1)?Z:add(Z,1)),W=mn(B1,X,add(Y,1));return [X,Y,Z,W]}
 const af=(b,r)=>t(b,r).map((x,i)=>{let y=t(b,r+2)[i];if((x===Infinity)!==(y===Infinity))throw Error('infinity change');return x===Infinity?[Infinity,0]:[x,y-x]});
 let affineChecks=0,maxOff=-Infinity,lowMax=-1,constantMax=-1;
 for(let b of boards)for(let r=0;r<=24;r++)for(let x of t(b,r).slice(0,2)){if(finite(x)){maxOff=Math.max(maxOff,x-r);lowMax=Math.max(lowMax,x)}}
 for(let b of boards)for(let r of [21,22,23,24]){
 let a=af(b,r);for(let i=0;i<4;i++){if(![0,2].includes(a[i][1])||a[i][0]===-1&&a[i][1]!==0)throw Error("slope");if(i<2&&finite(a[i][0])&&!a[i][1])constantMax=Math.max(constantMax,a[i][0]);if(i<2&&finite(a[i][0])&&a[i][0]-r>2)throw Error("offset")}
 if(r<23){let q=af(b,r+2);if(!a.every((x,i)=>eq(add(x,x[1]),q[i])))throw Error("wrap");continue}
 let opts=moves(b),L=opts[1].map(seq=>af(seq.at(-1),r-seq.length+1)),R=opts[0].map(seq=>af(seq.at(-1),r-seq.length+1));
 let out=sol(mx(constant(-1),...L.map(x=>x[2])),mx(constant(-1),...L.map(x=>x[3])),mn(constant(Infinity),...R.map(x=>x[0])),mn(constant(Infinity),...R.map(x=>x[1])));
 if(!a.every((x,i)=>eq(x,out[i])))throw Error("affine "+b+":"+r);affineChecks+=4;
 }

 const get=(seq,r)=>{let d=Math.min(r,seq.length-1);return [seq[d],r-d]};
 function makeGood(root=null,special=true){let memo=new Map();
 function good(b,s){if(!s)b=b.map(x=>low(top(x)));b=canon(b);let k=b.join()+":"+s;if(memo.has(k))return memo.get(k);
 let p=t(b,s),g=p[0]===-1,z=g&&p[2]>=0;
 if(!g||!z)for(let seq of moves(b)[0]){let [c,q]=get(seq,s),v=t(c,q);if(!(root===null?v.slice(0,2).some(finite):v.slice(0,2).some(x=>x<=root-10)||special&&q===root-1&&c.every(x=>!x)))continue;
 let a=moves(c)[1].map(y=>good(...get(y,q)));if(a.every(x=>x&1)){g=true;if(a.some(x=>x&2))z=true}if(z)break}
 let ans=+g+2*(+z);memo.set(k,ans);return ans}
 return good}
 let far=makeGood(),layers=[];for(let r=0;r<=30;r++)layers.push(boards.map(b=>far(b,r)).join(""));
 for(let r=23;r<=26;r++)if(layers[r]!==layers[r+2])throw Error("far repeat");
 let zeroBudgetMax=-1;
 for(let j=0;j<5**4;j++){let b=Array.from({length:4},(_,i)=>low(Math.floor(j/5**i)%5));for(let x of t(b,0).slice(0,2))if(finite(x))zeroBudgetMax=Math.max(zeroBudgetMax,x)}
 if(zeroBudgetMax>28||maxOff!==2||constantMax>1)throw Error("bounds");
 let e=Array(4).fill(0);for(let r=15;r<=24;r++){let p=t(e,r);if(p.join()!==[r-8,r-8,r-9,r-9].join())throw Error("root threshold")}
 for(let r of [23,24])if(af(e,r).some((x,i)=>x[0]!==r-(i<2?8:9)||x[1]!==2))throw Error("root affine");
 const results=[],finiteChecks=[];
 for(let r=16;r<=39;r++)for(let special of [false,true]){
 let g=makeGood(r,special),root=moves(e)[1].map(seq=>({b:seq[0],v:g(...get(seq,r))}));
 if(root.some(({b,v})=>b.join()!=="0,3,3,0"&&v!==3)||special&&root.some(x=>x.v!==3))throw Error("root reduction "+r);
 if(r<38){finiteChecks.push({r,special,root:root.map(x=>x.v)});continue}
 let checks=0;for(let s=r-15;s<=r-12;s++)for(let b of boards){if(g(b,s)!==far(b,s))throw Error("far agreement");checks++}
 results.push({r,special,root,checks,nearCounts:Array.from({length:12},(_,i)=>[boards.filter(b=>g(b,r-11+i)&1).length,boards.filter(b=>g(b,r-11+i)&2).length])});
 }
 return {N,affineChecks,maxOff,lowMax,constantMax,zeroBudgetMax,farCounts:layers.map(s=>[...s].filter(x=>x!=="0").length),farZero:layers.map(s=>[...s].filter(x=>x==="3").length),finiteChecks,results};
 }
}
console.log(JSON.stringify(verify(),null,2));

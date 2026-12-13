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
  function profile(b,r,rev=1){if(!r)b=b.map(x=>low(top(x)));b=canon(b);let k=b.join()+":"+r+":"+rev;if(mem.has(k))return mem.get(k);let opts=moves(b),L=opts[rev].map(seq=>{let d=Math.min(r,seq.length-1);return profile(seq[d],r-d,rev)}),R=opts[1-rev].map(seq=>{let d=Math.min(r,seq.length-1);return profile(seq[d],r-d,rev)});let a=-1,c=Infinity,ans=[];for(let j=0;j<3;j++){let A0=a,A1=a,B0=c,B1=c;for(let t of L){A0=Math.max(A0,t[4*j+2]);A1=Math.max(A1,t[4*j+3])}for(let t of R){B0=Math.min(B0,t[4*j]);B1=Math.min(B1,t[4*j+1])}let q=solve(A0,A1,B0,B1);ans.push(...q);a=Math.max(a,q[2],q[3]);c=Math.min(c,q[0],q[1])}mem.set(k,ans);return ans}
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


 const pos=(b,r)=>profile(b,r,0).slice(0,4),afp=(b,r)=>pos(b,r).map((v,i)=>{if(v!==pos(b,r+2)[i])throw Error("positive slope");return [v,0]});
 let positiveAffineChecks=0;
 for(let b of boards)for(let r of [21,22,23,24]){
 let a=afp(b,r);
 if(r<23){if(!a.every((v,i)=>eq(v,afp(b,r+2)[i])))throw Error("positive base");continue}
 let opts=moves(b),L=opts[0].map(seq=>afp(seq.at(-1),r-seq.length+1)),R=opts[1].map(seq=>afp(seq.at(-1),r-seq.length+1));
 let out=sol(mx(constant(-1),...L.map(x=>x[2])),mx(constant(-1),...L.map(x=>x[3])),mn(constant(Infinity),...R.map(x=>x[0])),mn(constant(Infinity),...R.map(x=>x[1])));
 if(!a.every((x,i)=>eq(x,out[i])))throw Error("positive affine");positiveAffineChecks+=4;
 }
 const e=Array(4).fill(0),idx=new Map(boards.map((b,i)=>[b.join(),i])),id=b=>idx.get(canon(b).join()),mass=b=>b.reduce((s,x)=>s+pc(x),0);
 const es=boards.map(b=>moves(b).map(side=>side.map(seq=>{let j=id(seq.at(-1)),cost=seq.length-1;if(j===undefined||cost>2)throw Error("closure");if(!cost&&mass(boards[j])<=mass(b))throw Error("order");return [j,cost]})));
 const pairs=[];for(let a=0;a<N;a++)for(let b=0;b<N;b++)pairs.push(a*N+b);pairs.sort((x,y)=>mass(boards[Math.floor(y/N)])+mass(boards[y%N])-mass(boards[Math.floor(x/N)])-mass(boards[x%N]));
 const n2=N*N,K=10,B=25;
 const A=id(e),V=id([7,0,0,0]),W=id([0,7,0,0]),P0=id([3,3,0,7]);
 const sig=(b,r)=>pos(b,r).map((v,i)=>v>=0?-v:t(b,r)[(i+2)%4]+1);
 const afs=(b,r)=>sig(b,r).map((v,i)=>{let w=sig(b,r+2)[i];if(Number.isFinite(v)!==Number.isFinite(w)||!Number.isFinite(v)&&v!==w)throw Error("signed infinity");return Number.isFinite(v)?[v,w-v]:[v,0]});
 const P=Array.from({length:2},(_,p)=>Array.from({length:K+3},(_,k)=>boards.map(b=>afs(b,B+p+k))));
 function strict(x,y){if(x[0]===y[0]&&!Number.isFinite(x[0]))return false;if(x[0]===Infinity||y[0]===-Infinity)return true;if(y[0]===Infinity||x[0]===-Infinity)return false;return x[0]>y[0]&&x[1]>=y[1]}
 function base(a,b,delta,p){let A=P[p][Math.max(0,delta)][a],B=P[p][Math.max(0,-delta)][b];if(delta===0&&a===b)return 1; if(B.some((x,i)=>strict(x,A[i])))return 2;if([0,1].some(i=>strict(A[i],B[i+2])))return 1;return 0}
 const seeds=Array.from({length:2},(_,p)=>Array.from({length:2*K+1},(_,d)=>{let ar=new Uint8Array(n2);for(let x of pairs)ar[x]=base(Math.floor(x/N),x%N,d-K,p);return ar}));
 const F=[],ids=new Map(),fm=new Map(),cuts=[];
 function form(L,R){L=[...new Set(L)].sort((a,b)=>a-b);R=[...new Set(R)].sort((a,b)=>a-b);let k=L+"|"+R;if(!ids.has(k)){ids.set(k,F.length);F.push([L,R])}return ids.get(k)}
 function game(b,r){if(!r)b=b.map(x=>low(top(x)));b=canon(b);let k=b.join()+":"+r;if(fm.has(k))return fm.get(k);let [L,R]=moves(b).map(side=>side.map(seq=>{let d=Math.min(r,seq.length-1);return game(seq[d],r-d)}));let a=form(L,R);fm.set(k,a);if(!cuts[a])cuts[a]=sig(b,r);else if(cuts[a].some((v,i)=>v!==sig(b,r)[i]))throw Error("form profile");return a}
 const gr=Array.from({length:B+K+3},(_,r)=>boards.map(b=>game(b,r))),FN=F.length,cm=new Uint8Array(FN*FN);
 let comparisons=0,boundaryCalls=0,baseChecks=0;
 function le(a,b){if(a===b)return 1;let A=cuts[a],B=cuts[b];if(A.some((x,i)=>x<B[i]))return 2;if([0,1].some(i=>B[i+2]<A[i]))return 1;let k=a*FN+b;if(cm[k])return cm[k];comparisons++;return cm[k]=F[a][0].some(x=>le(b,x)===1)||F[b][1].some(x=>le(x,a)===1)?2:1}
 for(let r=16;r<=25;r++){if(le(gr[r][A],gr[r-1][A])!==1||le(gr[r-1][A],gr[r][A])!==2||le(gr[r][W],gr[r][V])!==1||le(gr[r][V],gr[r][W])!==2)throw Error("base order "+r);baseChecks+=4}
 const hist=[],layers=[];
 let repeat=null;
 for(let r=B;r<B+35;r++){
 const p=(r-B)%2,L=seeds[p].map(x=>x.slice());layers.push(L);
 function lookup(a,ra,b,rb){let m=Math.min(ra,rb),d=ra-rb;if(m<B){boundaryCalls++;return le(gr[ra][a],gr[rb][b])}if(Math.abs(d)>K)return base(a,b,d,(m-B)%2);return layers[m-B][d+K][a*N+b]}
 for(let k=0;k<=K;k++)for(let x of pairs)for(let d of k===0?[0]:[k,-k]){
 let arr=L[d+K];if(arr[x])continue;let a=Math.floor(x/N),b=x%N,ra=r+Math.max(0,d),rb=r+Math.max(0,-d),all=true,fail=false;
 for(let [c,cost] of es[a][0]){let v=lookup(b,rb,c,ra-cost);if(v===1){fail=true;break}if(v!==2)all=false}
 if(!fail)for(let [c,cost] of es[b][1]){let v=lookup(c,rb-cost,a,ra);if(v===1){fail=true;break}if(v!==2)all=false}
 arr[x]=fail?2:all?1:0;
 }
 let counts=[0,0,0];for(let a of L)for(let x of a)counts[x]++;
 let mono=L[K+1][A*N+A],reverse=L[K-1][A*N+A],AB=L[K][W*N+V],BA=L[K][V*N+W],pG=[L[K+2][P0*N+A],L[K-2][A*N+P0]];
 if(mono!==1||reverse!==2||AB!==1||BA!==2)throw Error("target "+r);
 hist.push({r,counts,mono,reverse,AB,BA,pG});
 for(let p=2;p<=12;p+=2){if(layers.length>=p+4&&[0,1].every(j=>layers.at(-1-j).every((a,i)=>a.every((v,k)=>v===layers.at(-1-j-p)[i][k])))){repeat={r,period:p,comparedLayers:2,coordinates:2*(2*K+1)*n2};break}}
 if(repeat)break;
 }
 if(!repeat)throw Error("no full layer repetition");
 return {N,K,B,FN,affineChecks,positiveAffineChecks,comparisons,boundaryCalls,baseChecks,repeat,hist};
 }
}
console.log(JSON.stringify(verify(),null,2));

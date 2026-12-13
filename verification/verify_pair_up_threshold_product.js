function verify(){
 const n=4,top=x=>x?32-Math.clz32(x):0,pc=x=>{let t=0;while(x){x&=x-1;t++}return t},low=h=>(1<<h)-1;
 function clear(b){let d=b.map(x=>{let y=x&(x>>1)&(x>>2)&(x>>3);return y|y<<1|y<<2|y<<3});for(let i=0;i<=n-4;i++){let y=b[i]&b[i+1]&b[i+2]&b[i+3];for(let j=i;j<i+4;j++)d[j]|=y}return d.some(Boolean)?b.map((x,i)=>low(pc(x&~d[i]))):null}
 const F=[],ids=new Map();function form(L=[],R=[]){L=[...new Set(L)].sort((a,b)=>a-b);R=[...new Set(R)].sort((a,b)=>a-b);let k=L+"|"+R;if(!ids.has(k)){ids.set(k,F.length);F.push([L,R])}return ids.get(k)}
 const zero=form(),star=form([zero],[zero]),up=form([zero],[star]),down=form([star],[zero]);
 const memo=new Map();function game(b,r){if(!r)b=b.map(x=>low(top(x)));let s=b.join(),t=b.slice().reverse().join();if(s>t){b=b.slice().reverse();s=t}let k=s+":"+r;if(memo.has(k))return memo.get(k);let L=[],R=[];for(let [p,w,d] of [[0,1,3],[2,2,2],[1,3,1]])for(let i=0;i+w<=n;i++){let y=Math.max(...b.slice(i,i+w).map(top));if(y+d>n)continue;let c=b.slice(),q=r;for(let j=i;j<i+w;j++)c[j]|=low(d)<<y;let a;while(q&&(a=clear(c))){c=a;q--}let g=game(c,q);if(p!==1)L.push(g);if(p!==0)R.push(g)}let v=form(L,R);memo.set(k,v);return v}
 const addm=new Map();function add(a,b){if(a===zero)return b;if(b===zero)return a;if(a>b)return add(b,a);let k=a+","+b;if(addm.has(k))return addm.get(k);let c=form([...F[a][0].map(x=>add(x,b)),...F[b][0].map(x=>add(a,x))],[...F[a][1].map(x=>add(x,b)),...F[b][1].map(x=>add(a,x))]);addm.set(k,c);return c}
 const inc=a=>a===-1?-1:a+1;
 function solve(A0,A1,B0,B1){let X=A0===-1||B1===-1?A0:B0===-1?Math.max(A0,Math.min(B1+1,A1+2)):Math.max(A0,Math.min(B1+1,Math.max(A1+2,B0+3)));let Z=Math.min(B0,X+1),Y=Math.max(A1,inc(Z)),W=Math.min(B1,X,Y+1);return [X,Y,Z,W]}
 const prof=[[],[]],tau=[];
 function profile(a,rev){if(prof[rev][a])return prof[rev][a];let L=F[a][rev],R=F[a][1-rev],ls=L.map(x=>profile(x,rev)),rs=R.map(x=>profile(x,rev)),A=[-1,-1],B=[Infinity,Infinity];for(let j=0;j<2;j++){for(let t of ls)A[j]=Math.max(A[j],t[j+2]);for(let t of rs)B[j]=Math.min(B[j],t[j])}return prof[rev][a]=solve(...A,...B)}
 function cut(a){if(tau[a])return tau[a];let p=profile(a,0),q=profile(a,1);return tau[a]=p.map((v,i)=>v>=0?-v:q[(i+2)%4]+1)}

 const G=Array.from({length:21},(_,r)=>game([0,0,0,0],r));
 const N=F.length;let mem=new Uint32Array(N*N),hits=0,nodes=0,shorts=0;
 const enc=x=>x===Infinity?255:x+1,dec=x=>x===255?Infinity:x-1;
 const pack=t=>(enc(t[0])|enc(t[1])<<8|enc(t[2])<<16|enc(t[3])<<24)>>>0;
 const unpack=t=>[dec(t&255),dec((t>>>8)&255),dec((t>>>16)&255),dec(t>>>24)];
 const nil=pack([-1,-1,-1,-1]),z=pack(profile(zero,0));
 const visited=new Uint8Array(N*N);
 function pair(a,b){
  let i=a*N+b;if(visited[i]){hits++;return mem[i]}visited[i]=1;nodes++;
  if(a===b)return mem[i]=z;
  let A=cut(a),B=cut(b);
  if([0,1].every(e=>[0,1].some(k=>B[(k^e)+2]+1<A[k]))){shorts++;return mem[i]=nil}
  let l0=-1,l1=-1,r0=Infinity,r1=Infinity;
  const L=(x,y)=>{let t=pair(x,y);l0=Math.max(l0,dec((t>>>16)&255));l1=Math.max(l1,dec(t>>>24))};
  const R=(x,y)=>{let t=pair(x,y);r0=Math.min(r0,dec(t&255));r1=Math.min(r1,dec((t>>>8)&255))};
  for(let x of F[a][0])L(x,b);for(let y of F[b][1])L(a,y);
  for(let x of F[a][1])R(x,b);for(let y of F[b][0])R(a,y);
  let t=solve(l0,l1,r0,r1);if(t.some(x=>x!==Infinity&&x>253))throw Error("packing");
  return mem[i]=pack(t);
 }
 let results=[];
 for(let r=15;r<=18;r++)for(let d=1;d<=2;d++){let a=G[r],b=G[r+d],p=unpack(pair(a,b)),q=unpack(pair(b,a));let t=p.map((v,i)=>v>=0?-v:q[(i+2)%4]+1);
  let expected=d===2?[2,3,2,1]:[2,1,0,r===17?1:0];
  if(p.join()!==expected.join()||q.some(x=>x!==-1))throw Error("root threshold");
  results.push({r,d,p,q,t})
 }
 // Independent explicit sum forms for small budgets only. These are created after N is fixed.
 const negMemo=new Map();function neg(a){if(negMemo.has(a))return negMemo.get(a);let t=form(F[a][1].map(neg),F[a][0].map(neg));negMemo.set(a,t);return t}
 let sumChecks=0;
 for(let r=0;r<=5;r++)for(let s=0;s<=5;s++){let a=G[r],b=G[s],t=unpack(pair(a,b)),v=profile(add(a,neg(b)),0);if(t.join()!==v.join())throw Error("sum form");sumChecks+=4}
 return {N,nodes,hits,shorts,sumChecks,results};
}
console.log(JSON.stringify(verify(),null,2));

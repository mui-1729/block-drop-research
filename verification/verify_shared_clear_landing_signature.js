function verify(){
 const low=n=>2**n-1, interval=(a,b)=>low(b)^low(a),top=v=>v?32-Math.clz32(v):0,pc=v=>{let c=0;while(v){v&=v-1;c++}return c};
 function tail(v){let a=top(v),l=0;while(a>0&&(v&(1<<(a-1)))){l++;a--}return l}
 function masks(b,h){let m=b.map(v=>{let x=0;for(let y=0;y+4<=h;y++)if((v&(15<<y))===(15<<y))x|=15<<y;return x});for(let j=0;j+4<=b.length;j++){let x=b[j]&b[j+1]&b[j+2]&b[j+3];for(let i=j;i<j+4;i++)m[i]|=x}return m}
 function floors(L,w,h){let l=Array(w).fill(h);for(let [i,k,y] of L)for(let j=i;j<i+k;j++)l[j]=Math.min(l[j],y);return l}
 function signature(b,h,cap){let w=b.length,T=b.map(top),L=[];for(let k=1;k<=3;k++)for(let i=0;i+k<=w;i++){let y=Math.max(...T.slice(i,i+k));if(y+4-k<=h)L.push([i,k,y])}let a=floors(L,w,h),s=b.map((v,i)=>T[i]===a[i]&&a[i]<h?tail(v):0),P=b.map((v,i)=>v|interval(a[i],h)),J=[];for(let j=0;j+4<=w;j++)J.push(P[j]&P[j+1]&P[j+2]&P[j+3]);return {L,p:b.map(v=>cap?Math.min(pc(v),7):pc(v)),s,J}}
 // frozen support is always ignored, even if a frozen column's top equals h.
 function step(S,h,m,r){let w=S.p.length,[i,k,y]=m,d=4-k,z=y+d,a=floors(S.L,w,h),A=a.slice(),p=S.p.slice(),s=S.s.slice(),J=S.J.slice(),rm=Array(w).fill(0),cap=r>=2;
  for(let j=i;j<i+k;j++){s[j]=d+(y===a[j]?s[j]:0);A[j]=z;p[j]=cap?Math.min(7,p[j]+d):p[j]+d;if(s[j]>=4)rm[j]|=interval(z-s[j],z);for(let v=Math.max(0,j-3);v<=Math.min(j,J.length-1);v++)J[v]&=~interval(a[j],y)}
  for(let j=0;j<J.length;j++){let x=J[j]&low(Math.min(...A.slice(j,j+4)));for(let v=j;v<j+4;v++)rm[v]|=x}
  if(rm.some(Boolean)){let c=S.p.map((v,j)=>cap&&v===7?4:(cap?Math.min(4,v+(j>=i&&j<i+k?d:0)-pc(rm[j])):v+(j>=i&&j<i+k?d:0)-pc(rm[j])));let b=c.map(low),q=r-1;if(q){let m2=masks(b,h);if(m2.some(Boolean)){b=b.map((v,j)=>low(pc(v&~m2[j])));q--}}return {b,r:q}}
  let L=S.L.map(([j,k0,y0])=>[j,k0,j<i+k&&i<j+k0?Math.max(y0,z):y0]).filter(([j,k0,y0])=>y0+4-k0<=h),a2=floors(L,w,h);
  for(let j=0;j<w;j++){if(a2[j]<A[j])throw Error("floor monotonic");if(a2[j]!==A[j]||a2[j]===h)s[j]=0;for(let v=Math.max(0,j-3);v<=Math.min(j,J.length-1);v++)J[v]&=~interval(A[j],a2[j])}
  return {S:{L,p,s,J},r}
 }
 function ref(b,h,m,r){let [i,k,y]=m,a=b.slice();for(let j=i;j<i+k;j++)a[j]|=interval(y,y+4-k);let q=r;while(q){let rm=masks(a,h);if(!rm.some(Boolean))break;a=a.map((v,j)=>low(pc(v&~rm[j])));q--}return q===r?{S:signature(a,h,r>=2),r}:{b:a,r:q}}
 let seed=618751;function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>6)%n}
 let boards=0,moves=0,events=0,safe=0,examples=0;
 function audit(b,h){if(masks(b,h).some(Boolean))throw Error("unstable");boards++;for(let r of [1,2,3]){let S=signature(b,h,r>=2);for(let m of S.L){let a=step(S,h,m,r),c=ref(b,h,m,r);if(JSON.stringify(a)!==JSON.stringify(c))throw Error(JSON.stringify({b,h,m,r,a,c}));moves++;if(a.r<r)events++;else safe++}}}
 for(let n=7;n<=25;n++){let a=Array(n).fill(0);a[2]=a[4]=1<<(n-2);a[3]=1|(1<<(n-3));let b=a.slice();b[3]=(1<<(n-4))|(1<<(n-3));if(JSON.stringify(signature(a,n,false))!==JSON.stringify(signature(b,n,false))||tail(a[3])===tail(b[3]))throw Error("witness");audit(a,n);audit(b,n);examples++}
 for(let k=0;k<2500;k++){let h=1+rand(25),w=1+rand(18),b=Array.from({length:w},()=>rand(2**h)),m=masks(b,h);b=b.map((v,i)=>v&~m[i]);audit(b,h)}
 // Actual reachable witness for the 5x5 dominance theorem.
 let b=Array(5).fill(0);for(let [i,k] of [[0,2],[0,3],[3,2]]){let y=Math.max(...b.slice(i,i+k).map(top));for(let j=i;j<i+k;j++)b[j]|=interval(y,y+4-k);if(masks(b,5).some(Boolean))throw Error("history")}
 if(b.join()!=="7,7,4,3,3")throw Error("parent");
 let A=b.slice(),B=b.slice();for(let j=2;j<5;j++)A[j]|=8;for(let j=2;j<4;j++)B[j]|=24;if(masks(A,5).some(Boolean)||masks(B,5).some(Boolean))throw Error("siblings");
 let SA=signature(A,5,false),SB=signature(B,5,false);
 if(JSON.stringify(SA.L.filter(x=>x[1]!==3))!==JSON.stringify([[0,2,3]])||JSON.stringify(SB.L.filter(x=>x[1]!==1))!==JSON.stringify([[0,2,3]]))throw Error("options");
 for(let r=1;r<=3;r++){let a=ref(A,5,[0,2,3],r),c=ref(B,5,[0,2,3],r);if(JSON.stringify(a)!==JSON.stringify(c)||a.b.join()!=="0,0,1,3,3"||a.r!==r-1)throw Error("pivot")}
 return {boards,moves,events,safe,examples,reachablePivot:true};
}
console.log(JSON.stringify(verify()));

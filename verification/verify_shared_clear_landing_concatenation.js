function verify(){
 const low=n=>2**n-1,interval=(a,b)=>low(a)^low(b),top=v=>v?32-Math.clz32(v):0;
 function pc(v){let c=0;while(v){v&=v-1;c++}return c}
 function tail(v){let t=top(v),c=0;while(t&&(v&(1<<(t-1)))){t--;c++}return c}
 function floors(L,w,h){let a=Array(w).fill(h);for(let [i,k,y] of L)for(let j=i;j<i+k;j++)a[j]=Math.min(a[j],y);return a}
 function direct(b,h,cap){let w=b.length,t=b.map(top),L=[];for(let k=1;k<=3;k++)for(let i=0;i+k<=w;i++){let y=Math.max(...t.slice(i,i+k));if(y+4-k<=h)L.push([i,k,y])}let a=floors(L,w,h),P=b.map((v,i)=>v|interval(a[i],h)),J=[];for(let i=0;i+4<=w;i++)J.push(P[i]&P[i+1]&P[i+2]&P[i+3]);return {h,L,p:b.map(v=>cap?Math.min(pc(v),7):pc(v)),s:b.map((v,i)=>a[i]<h&&t[i]===a[i]?tail(v):0),J,first:b.slice(0,5),last:b.slice(-5)}}
 function merge(A,B){
  let h=A.h,u=A.p.length,v=B.p.length,w=u+v,b=Array(w).fill(null);
  function place(S,offset){let n=S.p.length;S.first.forEach((x,i)=>b[offset+i]=x);S.last.forEach((x,i)=>b[offset+n-S.last.length+i]=x)}
  place(A,0);place(B,u);
  let L=A.L.concat(B.L.map(([i,k,y])=>[i+u,k,y]));
  for(let k=2;k<=3;k++)for(let i=Math.max(0,u-k+1);i<u&&i+k<=w;i++){let y=Math.max(...b.slice(i,i+k).map(x=>{if(x===null)throw Error("edge unavailable");return top(x)}));if(y+4-k<=h)L.push([i,k,y])}
  L.sort((x,y)=>x[1]-y[1]||x[0]-y[0]);
  let old=floors(A.L,u,h).concat(floors(B.L,v,h)),a=floors(L,w,h),s=A.s.concat(B.s);
  for(let i=0;i<w;i++)if(a[i]!==old[i]){if(b[i]===null)throw Error("support unavailable");s[i]=a[i]<h&&top(b[i])===a[i]?tail(b[i]):0}
  let J=[];for(let i=0;i+4<=w;i++){
   let change=i<u&&i+4>u||a.slice(i,i+4).some((x,j)=>x!==old[i+j]);
   if(!change)J.push(i+4<=u?A.J[i]:B.J[i-u]);else{
    let p=low(h);for(let j=i;j<i+4;j++){if(b[j]===null)throw Error("window unavailable");p&=b[j]|interval(a[j],h)}J.push(p)
   }
  }
  return {h,L,p:A.p.concat(B.p),s,J,first:b.slice(0,5),last:b.slice(-5)}
 }
 function stable(b,h){let m=b.map(v=>{let x=0;for(let y=0;y+4<=h;y++)if((v&(15<<y))===(15<<y))x|=15<<y;return x});for(let j=0;j+4<=b.length;j++){let x=b[j]&b[j+1]&b[j+2]&b[j+3];for(let i=j;i<j+4;i++)m[i]|=x}return b.map((v,i)=>v&~m[i])}
 let seed=181209;function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n}
 let boards=0,checks=0,changed=0;
 for(let z=0;z<4000;z++){let h=1+rand(25),w=1+rand(50),b=stable(Array.from({length:w},()=>rand(2**h)),h),i=rand(w+1),j=i+rand(w-i+1);for(let cap of [false,true]){
  let A=direct(b.slice(0,i),h,cap),B=direct(b.slice(i,j),h,cap),C=direct(b.slice(j),h,cap),S=direct(b,h,cap);
  for(let M of [merge(merge(A,B),C),merge(A,merge(B,C))]){if(JSON.stringify(M)!==JSON.stringify(S))throw Error(JSON.stringify({b,h,i,j,cap,M,S}));checks++}
  if(floors(S.L,w,h).some((x,k)=>x!==floors(A.L,i,h).concat(floors(B.L,j-i,h),floors(C.L,w-j,h))[k]))changed++
 }boards++}
 return {boards,checks,changed};
}
console.log(JSON.stringify(verify()));

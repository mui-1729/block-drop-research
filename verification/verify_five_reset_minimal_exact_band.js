function verify(){
 const h=5,w=5,low=n=>(1<<n)-1,top=x=>x?32-Math.clz32(x):0,pop=x=>{let n=0;while(x){x&=x-1;n++}return n};
 const key=b=>b.join(","),fmt=b=>b.map(top).join(""),canon=b=>fmt(b)<=fmt(b.slice().reverse())?b:b.slice().reverse();
 function clear(b){const D=b.map(x=>((x&15)===15?15:0)|((x&30)===30?30:0));for(let i=0;i<2;i++){let m=b[i]&b[i+1]&b[i+2]&b[i+3];for(let j=i;j<i+4;j++)D[j]|=m}if(!D.some(Boolean))return null;return b.map((x,i)=>low(pop(x&~D[i])))}
 const mm=new Map();function moves(b,t){let k=key(b)+":"+t;if(mm.has(k))return mm.get(k);let a=[];for(let [name,k,d] of t?[["H",3,1],["S",2,2]]:[["V",1,3],["S",2,2]])for(let i=0;i+k<=w;i++){let y=Math.max(...b.slice(i,i+k).map(top));if(y+d>h)continue;let c=b.slice();for(let j=i;j<i+k;j++)c[j]|=low(d)<<y;let seq=[c],p;while(p=clear(c))seq.push(c=p);a.push({name:name+(i+1),seq})}mm.set(k,a);return a}
 const memo=new Map();function ordinary(b,t,r){if(!r)b=b.map(x=>low(top(x)));b=canon(b);let k=key(b)+":"+t+":"+r;if(memo.has(k))return memo.get(k);let a=moves(b,t).map(({seq})=>{let d=Math.min(r,seq.length-1);return ordinary(seq[d],1-t,r-d)});let v=t?a.every(Boolean):a.some(Boolean);memo.set(k,v);return v}
 function phaseMask(c){
 const pat=a=>a.map(x=>x?"x":"0").join("");
 let rev=c.slice().reverse(),p=pat(c),q=pat(rev);
 if(p>q||p===q&&c.join("")>rev.join("")){c=rev;p=q}
 const v=c.filter(Boolean),[a,b,d,e]=v;
 const T=15,F=0,E=5,O=10,A=13,B=7;
 switch(p){
 case "00000":return T;
 case "00x00":case "000x0":case "0000x":return a===1?T:F;
 case "0x0x0":case "0x00x":return a===1&&b===1?T:F;
 case "00xx0":case "000xx":return a===b?T:F;
 case "x000x":return T;
 case "00x0x":return a===1?T:b===1?E:F;
 case "0xxx0":return a===1&&b===2&&d===1?F:b===1&&a!==d?A:T;
 case "00xxx":return a===1&&b===2&&d===1?F:a===2&&b===1&&d===1?B:T;
 case "x0x0x":return b===1?T:a===2&&d===2?F:O;
 case "0xx0x":return b===2?(a===1?O:d===1?T:E):(a===2&&d===1?F:T);
 case "x00xx":return b===2&&d===1?F:T;
 case "0x0xx":return a===1&&b===d?T:F;
 case "xx0xx":return a===1&&b===2||e===1&&d===2||v.every(x=>x===2)?F:T;
 case "x0xxx":return b===2&&d===2&&e===1?E:a===1&&b===1&&d===2&&e===1?F:T;
 default:throw Error("support "+p);
 }}
 const C=[];for(let i=0;i<3**w;i++){let b=Array.from({length:w},(_,j)=>low(Math.floor(i/3**j)%3));if(!clear(b)&&fmt(b)<=fmt(b.slice().reverse()))C.push(b)}
 const idx=new Map(C.map((b,i)=>[fmt(b),i])),mass=b=>b.reduce((s,x)=>s+pop(x),0),M=C.map(b=>phaseMask(b.map(top)));
 const edges=C.map(b=>moves(b,1).map(R=>({name:R.name,opts:moves(R.seq.at(-1),0).flatMap(L=>{let d=R.seq.length+L.seq.length-2,j=idx.get(fmt(canon(L.seq.at(-1))));if(d>3)throw Error("max events");return d&&j!==undefined?[{j,d,name:L.name}]:[]})})));

 const N=C.length,e=idx.get("00000"),s=idx.get("00022");
 const results=[];
 for(let cap of [7,8]){
  let W=[C.map(()=>false),C.map(b=>mass(b)<=cap&&ordinary(b,1,1))];
  for(let r=2;r<=7;r++)W.push(C.map((b,i)=>mass(b)<=cap&&(r>=5?edges[i].every(a=>a.opts.some(({j,d})=>W[r-d][j])):moves(b,1).every(R=>{
   let a=Math.min(r,R.seq.length-1),j=r-a;if(j<=1)return ordinary(R.seq[a],0,j);
   return moves(R.seq[a],0).some(L=>{let d=Math.min(j,L.seq.length-1),q=j-d;if(!a&&!d)return false;if(q<=1)return ordinary(L.seq[d],1,q);let k=idx.get(fmt(canon(L.seq[d])));return k!==undefined&&W[q][k]})
  }))));
  if(!ordinary(C[e],0,1)||!W.slice(1).every(v=>v[e])||!W.slice(2).every(v=>v[s]))throw Error("initial finite budgets");
  function constraints(q){
   return C.map((b,i)=>moves(b,1).map((R,k)=>{
    const rr=R.seq.length-1,Ls=moves(R.seq.at(-1),0),blocked=[],bad=edges[i][k].opts.map(()=>[]);
    for(let r=q+1;r<=q+3;r++){
     let a=Math.min(r,rr),j=r-a;
     if(j<=1){if(!ordinary(R.seq[a],0,j))blocked.push(r);continue}
     edges[i][k].opts.forEach((o,z)=>{let L=Ls.find(m=>m.name===o.name),d=Math.min(j,L.seq.length-1),s=j-d;if(s<=1){if(!ordinary(L.seq[d],1,s))bad[z].push(r)}else if(s<=q&&!W[s][o.j])bad[z].push(r)});
    }
    return {blocked,opts:edges[i][k].opts.map((o,z)=>({...o,bad:bad[z]}))};
   }));
  }
  const tail=r=>C.map((b,i)=>mass(b)<=cap&&Boolean(M[i]&(1<<((r%4+4)%4))));
  const terminal=constraints(5),V=new Map();
  for(let r=3;r<=5;r++)V.set(r,tail(r));
  const counts=[];
  for(let r=6;r<=24;r++){let a=tail(r).map((v,i)=>v&&terminal[i].every(R=>!R.blocked.includes(r)&&R.opts.some(o=>!o.bad.includes(r)&&V.get(r-o.d)[o.j])));V.set(r,a);counts.push(a.filter(Boolean).length)}
  const expected=cap===7?[49,51,52,51,51,46,48,43,40,34,34,29,29,18,12,4,0,0,0]:[50,52,53,52,52,47,49,44,41,35,35,30,29,18,12,4,0,0,0];
  if(counts.join()!==expected.join())throw Error("obstruction counts");
  const policies=[];
  for(let [q,p] of [[6,1],[6,2],[7,1]]){
   const T=constraints(q),mod=r=>(r%p+p)%p;
   let U=Array.from({length:p*N},(_,x)=>mass(C[x%N])<=cap);
   const valid=(x,U)=>{let t=Math.floor(x/N),i=x%N;return T[i].every(R=>!R.blocked.some(r=>mod(r)===t)&&R.opts.some(o=>!o.bad.some(r=>mod(r)===t)&&U[mod(t-o.d)*N+o.j]))};
   let hist=[U.filter(Boolean).length];while(true){let next=U.map((v,x)=>v&&valid(x,U));if(next.every((v,i)=>v===U[i]))break;U=next;hist.push(U.filter(Boolean).length)}
   let emp=Array.from({length:p},(_,t)=>U[t*N+e]),edge=Array.from({length:p},(_,t)=>U[t*N+s]);
   let both=emp.every(Boolean)&&edge.every(Boolean);
   if(both!==(p===2||q===7))throw Error("policy "+q+","+p);
   if(q===6&&p===1&&emp.some(Boolean))throw Error("empty constant policy");
   let count=U.filter(Boolean).length,expectedCount=q===6&&p===2?(cap===7?111:113):q===7?(cap===7?45:46):null;
   if(expectedCount!==null&&count!==expectedCount)throw Error("policy count");
   // Recheck actual chosen replies, for every full-return branch and every near-cutoff budget.
   let witnesses=0;
   for(let x=0;x<U.length;x++)if(U[x]){
    let t=Math.floor(x/N),i=x%N;
    for(const R of T[i]){if(R.blocked.some(r=>mod(r)===t))throw Error("blocked");const L=R.opts.find(o=>!o.bad.some(r=>mod(r)===t)&&U[mod(t-o.d)*N+o.j]);if(!L)throw Error("witness");witnesses++}
   }
   policies.push({q,p,count,hist,empty:emp,edge,witnesses,sets:Array.from({length:p},(_,t)=>C.filter((b,i)=>U[t*N+i]).map(fmt).sort())});
  }
  results.push({cap,baseCounts:W.slice(1).map(v=>v.filter(Boolean).length),obstruction:counts,policies});
 }
 return {boards:N,branches:edges.reduce((s,a)=>s+a.length,0),options:edges.flat().reduce((s,a)=>s+a.opts.length,0),ordinaryMemo:memo.size,results};
}
console.log(JSON.stringify(verify(),null,2));

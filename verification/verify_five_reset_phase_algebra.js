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
 const rotate=(m,d)=>((m<<d)|(m>>(4-d)))&15;
 const expected={
 "01120":["00211:2"],"00201":["10202:1"],"10201":["00201:1"],"01201":["00201:1","10221:1"],"00211":["00201:2","01120:2"],"10221":["10221:2"],"10202":["00201:1"],"01202":["12202:1"],"02202":["10202:1"],"12202":["02202:2"],"02201":["00201:1","10201:1"],"10211":["01120:2","10201:2"]
 };
 let checks=0,baseChecks=0,localChecks=0,results=[];
 for(let cap of [7,8]){
  let masks=M.map((m,i)=>mass(C[i])<=cap?m:0),hist=[C.map(()=>false),C.map((b,i)=>mass(b)<=cap&&ordinary(b,1,1))];
  for(let r=2;r<=13;r++){hist.push(C.map((b,i)=>mass(b)<=cap&&(r>=5?edges[i].every(a=>a.opts.some(({j,d})=>hist[r-d][j])):moves(b,1).every(R=>{let a=Math.min(r,R.seq.length-1),j=r-a;if(j<=1)return ordinary(R.seq[a],0,j);return moves(R.seq[a],0).some(L=>{let d=Math.min(j,L.seq.length-1),q=j-d;if(!a&&!d)return false;if(q<=1)return ordinary(L.seq[d],1,q);let k=idx.get(fmt(canon(L.seq[d])));return k!==undefined&&hist[q][k]})}))))}
  for(let i=0;i<C.length;i++)for(let r=11;r<=13;r++){if(hist[r][i]!==Boolean(masks[i]&(1<<(r%4))))throw Error("base "+cap+":"+fmt(C[i])+":"+r);baseChecks++}
  let counts={},critical=[];
  for(let i=0;i<C.length;i++){
   let m=masks[i];counts[m]=(counts[m]||0)+1;
   let value=mass(C[i])>cap?0:edges[i].reduce((a,R)=>a&R.opts.reduce((b,{j,d})=>b|rotate(masks[j],d),0),15);
   if(value!==m)throw Error("phase identity "+cap+":"+fmt(C[i]));checks++;
   if(mass(C[i])>cap)continue;
   let clauses=edges[i].filter(R=>!R.opts.some(({j})=>masks[j]===15)).map(R=>({name:R.name,terms:[...new Set(R.opts.filter(({j})=>masks[j]!==0).map(({j,d})=>fmt(C[j])+":"+d))].sort()}));
   if(m===0){if(!clauses.some(R=>!R.terms.length))throw Error("zero closure "+fmt(C[i]));}
   else if(expected[fmt(C[i])]){
    if(clauses.length!==1||clauses[0].terms.join()!==expected[fmt(C[i])].slice().sort().join())throw Error("symbolic expression "+fmt(C[i])+":"+JSON.stringify(clauses));
    critical.push({shape:fmt(C[i]),mask:m,...clauses[0]});
   }else if(m!==15||clauses.length)throw Error("constant closure "+fmt(C[i]));
   localChecks++;
  }
  results.push({cap,counts,baseCounts:hist.slice(1).map(v=>v.filter(Boolean).length),critical});
 }
 if(C.length!==99||Object.keys(expected).length!==12)throw Error("size");
 return {boards:C.length,branches:edges.reduce((s,a)=>s+a.length,0),returnOptions:edges.flat().reduce((s,a)=>s+a.opts.length,0),baseChecks,phaseIdentities:checks,localSymbolicChecks:localChecks,ordinaryMemo:memo.size,results}
}
console.log(JSON.stringify(verify(),null,2));

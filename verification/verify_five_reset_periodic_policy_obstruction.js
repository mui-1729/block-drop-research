function verify(){
 const h=5,w=5,low=n=>(1<<n)-1,top=x=>x?32-Math.clz32(x):0,pop=x=>{let n=0;while(x){x&=x-1;n++}return n};
 const key=b=>b.join(","),fmt=b=>b.map(top).join(""),canon=b=>fmt(b)<=fmt(b.slice().reverse())?b:b.slice().reverse();
 function clear(b){const D=b.map(x=>((x&15)===15?15:0)|((x&30)===30?30:0));for(let i=0;i<2;i++){let m=b[i]&b[i+1]&b[i+2]&b[i+3];for(let j=i;j<i+4;j++)D[j]|=m}if(!D.some(Boolean))return null;return b.map((x,i)=>low(pop(x&~D[i])))}
 const mm=new Map();function moves(b,t){let k=key(b)+":"+t;if(mm.has(k))return mm.get(k);let a=[];for(let [name,k,d] of t?[["H",3,1],["S",2,2]]:[["V",1,3],["S",2,2]])for(let i=0;i+k<=w;i++){let y=Math.max(...b.slice(i,i+k).map(top));if(y+d>h)continue;let c=b.slice();for(let j=i;j<i+k;j++)c[j]|=low(d)<<y;let seq=[c],p;while(p=clear(c))seq.push(c=p);a.push({name:name+(i+1),seq})}mm.set(k,a);return a}
 const memo=new Map();function ordinary(b,t,r){if(!r)b=b.map(x=>low(top(x)));b=canon(b);let k=key(b)+":"+t+":"+r;if(memo.has(k))return memo.get(k);let a=moves(b,t).map(({seq})=>{let d=Math.min(r,seq.length-1);return ordinary(seq[d],1-t,r-d)});let v=t?a.every(Boolean):a.some(Boolean);memo.set(k,v);return v}
 const C=[];for(let i=0;i<3**w;i++){let b=Array.from({length:w},(_,j)=>low(Math.floor(i/3**j)%3));if(!clear(b)&&fmt(b)<=fmt(b.slice().reverse()))C.push(b)}
 const idx=new Map(C.map((b,i)=>[fmt(b),i])),mass=b=>b.reduce((s,x)=>s+pop(x),0);
 const edges=C.map(b=>moves(b,1).map(R=>({name:R.name,opts:moves(R.seq.at(-1),0).flatMap(L=>{let d=R.seq.length+L.seq.length-2,j=idx.get(fmt(canon(L.seq.at(-1))));if(d>3)throw Error("max events");return d&&j!==undefined?[{j,d,name:L.name}]:[]})})));

 const terminal=C.map((b,i)=>moves(b,1).map((R,k)=>{
  const rr=R.seq.length-1, Ls=moves(R.seq.at(-1),0);
  let blocked=[],bad=edges[i][k].opts.map(()=>[]);
  for(let r=2;r<=4;r++){
   let a=Math.min(r,rr),j=r-a;
   if(j<=1){if(!ordinary(R.seq[a],0,j))blocked.push(r);continue}
   edges[i][k].opts.forEach((o,z)=>{
    let L=Ls.find(m=>m.name===o.name),d=Math.min(j,L.seq.length-1),s=j-d;
    if(s<=1&&!ordinary(L.seq[d],1,s))bad[z].push(r);
   });
  }
  return {blocked,opts:edges[i][k].opts.map((o,z)=>({...o,bad:bad[z]}))};
 }));
 const expected=[50,36,36,31,25,17,5,0,0,0],results=[];
 for(let cap of [7,8]){
  let U=new Map();for(let r=-1;r<=1;r++)U.set(r,C.map(b=>mass(b)<=cap));
  for(let r=2;r<=11;r++){
   let layer=C.map((b,i)=>mass(b)<=cap&&terminal[i].every(R=>!R.blocked.includes(r)&&R.opts.some(o=>!o.bad.includes(r)&&U.get(r-o.d)[o.j])));
   if(layer.filter(Boolean).length!==expected[r-2])throw Error("layer "+cap+":"+r);
   U.set(r,layer);
  }
  results.push({cap,counts:[...U].map(([r,a])=>[r,a.filter(Boolean).length]),lastNonempty:C.filter((b,i)=>U.get(8)[i]).map(fmt).sort()});
 }
 // This is a certificate for every positive period, not a test of finitely many periods.
 return {boards:C.length,branches:edges.reduce((s,a)=>s+a.length,0),options:edges.flat().reduce((s,a)=>s+a.opts.length,0),terminalRightRestrictions:terminal.flat().reduce((s,R)=>s+R.blocked.length,0),terminalReplyRestrictions:terminal.flat().flatMap(R=>R.opts).reduce((s,o)=>s+o.bad.length,0),ordinaryMemo:memo.size,results};
}
console.log(JSON.stringify(verify(),null,2));

function verify(){
 const n=7,low=h=>(1<<h)-1,top=x=>x?32-Math.clz32(x):0,pc=x=>{let p=0;while(x){p++;x&=x-1}return p},mass=b=>b.reduce((a,x)=>a+pc(x),0);
 function clear(b){let d=b.map(x=>{let y=x&(x>>1)&(x>>2)&(x>>3);return y|y<<1|y<<2|y<<3});for(let i=0;i+3<n;i++){let y=b[i]&b[i+1]&b[i+2]&b[i+3];for(let j=i;j<i+4;j++)d[j]|=y}if(!d.some(Boolean))return null;return b.map((x,i)=>low(pc(x&~d[i])))}
 function moves(b){let a=[];for(let [s,w,d] of [["V",1,3],["H",3,1],["S",2,2]])for(let i=0;i+w<=n;i++){let y=Math.max(...b.slice(i,i+w).map(top));if(y+d>n)continue;let c=b.slice();for(let j=i;j<i+w;j++)c[j]|=low(d)<<y;a.push({s,i,y,c})}return a}
 let seed=1729;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed};
 let C=[];for(let i=0;i<4**n;i++){let b=Array.from({length:n},(_,j)=>low((i>>(2*j))&3));if(!clear(b))C.push(b)}
 let tested=0,first=0,two=0,maxM=0,maxNet1=-Infinity,maxNet2=-Infinity,tight=0,seen=new Set();
 for(let trial=0;trial<40000;trial++){
  let b=C[trial<C.length?trial:rand()%C.length],s=0;
  for(let k=0;k<20;k++){
   let m=mass(b);if(m>38||clear(b))throw Error("stable density");maxM=Math.max(maxM,m);seen.add(b.join());tested++;
   const safe=[];
   for(let a of moves(b)){let c=clear(a.c),ss=s+(a.s==="S"?1:0);if(!c){safe.push(a);continue}
    let d=mass(a.c)-mass(c)-ss;if(d>21)throw Error("first "+JSON.stringify({b,a,s,d}));maxNet1=Math.max(maxNet1,d);tight+=+(d===21);first++;
    let z=clear(c);if(z){let d2=mass(a.c)-mass(z)-ss;if(d2>42||clear(z))throw Error("double");maxNet2=Math.max(maxNet2,d2);two++}
   }
   if(!safe.length)break;let a=safe[rand()%safe.length];b=a.c;s+=+(a.s==="S");
  }
 }
 let randomStable=0,randomMax=0;
 for(let t=0;t<100000;t++){let b=Array.from({length:n},()=>rand()>>>25);if(clear(b))continue;randomStable++;let m=mass(b);randomMax=Math.max(randomMax,m);if(m>38)throw Error("arbitrary density")}
 let B=Array(n).fill(0),order=[0,1,2,4,5,6,3];
 for(let i=0;i<n;i++){let a=moves(B).find(x=>x.s==="V"&&x.i===order[i]);let c=clear(a.c);if(Boolean(c)!==(i===n-1))throw Error("reset path");B=c||a.c}if(mass(B))throw Error("reset");
 const tail=[...Array.from({length:7},()=>["H",0]),...Array.from({length:7},()=>["H",3]),["V",6],["V",6]];
 for(let [s,i] of tail){let a=moves(B).find(a=>a.s===s&&a.i===i);if(!a)throw Error("zero tail");B=a.c}
 if(mass(B)!==48)throw Error("tail mass");
 return {compact:C.length,epochs:40000,stableVisits:tested,distinctStable:seen.size,firstBranches:first,twoBranches:two,maxStableMass:maxM,maxNet1,maxNet2,tight,randomStable,randomMax,resetMoves:7,zeroTailMoves:tail.length}
}
console.log(JSON.stringify(verify(),null,2));

// Finite sanity check of the stated analytic response rule.
function verify(){
 const w=5,pack=(k,h)=>Array.from({length:h},(_,y)=>+(y<k));
 function clear(B){const h=B[0].length,D=B.map(c=>c.map(()=>false));for(let i=0;i<w;i++)for(let y=0;y+4<=h;y++)if(B[i].slice(y,y+4).every(Boolean))for(let j=y;j<y+4;j++)D[i][j]=true;for(let i=0;i+4<=w;i++)for(let y=0;y<h;y++)if(B.slice(i,i+4).every(c=>c[y]))for(let j=i;j<i+4;j++)D[j][y]=true;if(!D.some(c=>c.some(Boolean)))return null;return B.map((c,i)=>pack(c.filter((v,y)=>v&&!D[i][y]).length,h))}
 function compact(B){return B.every(c=>c.every((v,y)=>v===+(y<c.lastIndexOf(1)+1)))}
 const heights=B=>B.map(c=>c.lastIndexOf(1)+1),N=B=>heights(B).filter(x=>x===3).length,M=B=>B.reduce((s,c)=>s+c.reduce((a,b)=>a+b,0),0),phi=B=>4*N(B)+M(B);
 function moves(B,t){let h=B[0].length,a=[];for(let [kind,k,d] of t?[["H",3,1],["S",2,2]]:[["V",1,3],["S",2,2]])for(let i=0;i+k<=w;i++){let y=Math.max(...heights(B).slice(i,i+k));if(y+d>h)continue;let C=B.map(c=>c.slice());for(let j=i;j<i+k;j++)for(let z=y;z<y+d;z++)C[j][z]=1;let e=0,c;while(c=clear(C)){C=c;e++}a.push({kind,i,y,B:C,e})}return a}
 let boards=0,branches=0,chosen={};
 for(let h=5;h<=8;h++)for(let i=0;i<4**w;i++){let B=Array.from({length:w},(_,j)=>pack((i>>(2*j))&3,h));if(clear(B)||!N(B))continue;boards++;
 for(let R of moves(B,1)){
 let C=R.B,cs=heights(C), candidates=moves(C,0),pick;
 const adjacent=(i,j)=>Math.min(i,j),neigh=i=>[i-1,i+1].filter(j=>j>=0&&j<w);
 const findS=(i,j)=>candidates.find(m=>m.kind==="S"&&m.i===adjacent(i,j)),findV=i=>candidates.find(m=>m.kind==="V"&&m.i===i);
 if(R.e){
  if(!N(C)){pick=M(C)?findV(cs.findIndex(x=>x>0)):candidates.find(m=>m.kind==="S")}
  else if(N(C)<=N(B)){let j=cs.indexOf(3);pick=findS(j,neigh(j)[0]);}
  else{let j=cs.findIndex((x,i)=>x===3&&heights(B)[i]!==3&&neigh(i).some(k=>cs[k]===0));if(j>=0)pick=findS(j,neigh(j).find(k=>cs[k]===0));}
 }else if(R.kind==="H"){
   let j=R.i===0?3:1;pick=findV(j);
 }else if(R.y===1){pick=findS(R.i,R.i+1)}
 else{
   const p=C.map(c=>c.reduce((a,b)=>a+b,0));
   let j=cs.findIndex((x,i)=>x===3&&neigh(i).some(k=>p[k]!==1));
   if(j>=0)pick=findS(j,neigh(j).find(k=>p[k]!==1));
   else pick=findV(2);
 }
 if(!pick||!compact(pick.B)||clear(pick.B)||R.e+pick.e===0||N(pick.B)>N(B)||phi(pick.B)>=phi(B))throw Error(JSON.stringify({h,B,R,pick}));
 branches++;const k=R.e?"right clear":R.kind+R.y;chosen[k]=(chosen[k]||0)+1;
 }
 }
 return {boards,branches,chosen};
}
console.log(JSON.stringify(verify()));

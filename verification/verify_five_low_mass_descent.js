function verify(){
 const w=5,pack=(n,h)=>Array.from({length:h},(_,i)=>+(i<n)),height=c=>c.lastIndexOf(1)+1,heights=B=>B.map(height),M=B=>B.reduce((s,c)=>s+c.reduce((a,b)=>a+b,0),0),N=B=>heights(B).filter(x=>x===3).length;
 function clear(B){let h=B[0].length,D=B.map(c=>c.map(()=>false));for(let i=0;i<w;i++)for(let y=0;y+4<=h;y++)if(B[i].slice(y,y+4).every(Boolean))for(let j=y;j<y+4;j++)D[i][j]=true;for(let i=0;i+4<=w;i++)for(let y=0;y<h;y++)if(B.slice(i,i+4).every(c=>c[y]))for(let j=i;j<i+4;j++)D[j][y]=true;if(!D.some(c=>c.some(Boolean)))return null;return B.map((c,i)=>pack(c.filter((v,y)=>v&&!D[i][y]).length,h))}
 function move(B,s,i){let h=B[0].length,k=s==="V"?1:s==="S"?2:3,d=s==="V"?3:s==="S"?2:1,y=Math.max(...heights(B).slice(i,i+k));if(i<0||i+k>w||y+d>h)throw Error("illegal");let C=B.map(c=>c.slice());for(let j=i;j<i+k;j++)for(let p=y;p<y+d;p++)C[j][p]=1;let e=0,c;while(c=clear(C)){C=c;e++}return {s,i,y,B:C,e}}
 function adj(j){return [j-1,j+1].filter(x=>x>=0&&x<w)}
 const form=B=>heights(B).join(""),ex=B=>["10202","20201"].includes(form(B))&&M(B)===5;
 function pick(B,R,helper=false){
  let c=heights(B),C=R.B,a=heights(C);
  if(helper){const t={H0:["S",3],H1:["V",0],H2:["V",0],S0:["S",1],S1:["S",0],S2:["S",1],S3:["V",0]};return move(C,...t[R.s+R.i])}
  if(R.e){if(N(C)){let j=a.indexOf(3);return move(C,"S",Math.min(j,adj(j).find(k=>a[k]===0)))}let j=a.findIndex(x=>x>0);return j<0?move(C,"S",0):move(C,"V",j)}
  if(R.s==="S"){if(R.y!==1)throw Error("unexpected S");return move(C,"S",R.i)}
  if(R.y===0)throw Error("unexpected H");
  let near=[R.i-1,R.i+3].filter(i=>i>=0&&i<5);
  if(R.y===1){return move(C,"V",near[0])}
  let j=near.find(i=>c[i]>0);
  if(j!==undefined)return move(C,"V",j);
  if(c.slice(R.i,R.i+3).every(x=>x>0))return move(C,"V",near[0]);
  if(R.i===1)throw Error("center sparse");
  if(R.i===0){let X=B.slice().reverse(),Y=move(X,"H",2),L=pick(X,Y);return move(C,L.s,w-(L.s==="V"?1:2)-L.i)}
  if(c[0]===2)return move(C,"S",0);
  if(c[2]===0)return move(C,"S",3);
  if(c[4]===0)return move(C,"V",1);
  if(form(B)!=="10202")throw Error("exception");
  return move(C,"S",0)
 }
 let boards=0,branches=0,exceptions=0,helperBranches=0,maxEvents=0;
 for(let h=5;h<=9;h++)for(let z=0;z<3**5;z++){let B=Array.from({length:w},(_,i)=>pack(Math.floor(z/3**i)%3,h));if(clear(B)||M(B)<=4)continue;boards++;
 for(let [s,k] of [["H",3],["S",2]])for(let i=0;i+k<=w;i++){let R=move(B,s,i),L=pick(B,R),exception=ex(B)&&s==="H"&&((form(B)==="10202"&&i===2)||(form(B)==="20201"&&i===0));
 if(clear(L.B)||N(L.B)||!L.B.every(c=>c.every((v,y)=>v===+(y<height(c))))||!(R.e+L.e))throw Error("return "+JSON.stringify({B,R,L}));
 if(exception){if(!["21202","20212"].includes(form(L.B)))throw Error("helper");exceptions++}else if(M(L.B)>=M(B))throw Error("descent "+JSON.stringify({B,R,L}));branches++;maxEvents=Math.max(maxEvents,R.e+L.e)}
 }
 for(let h=5;h<=9;h++){let B=[2,1,2,0,2].map(n=>pack(n,h));for(let [s,k] of [["H",3],["S",2]])for(let i=0;i+k<=w;i++){let R=move(B,s,i),L=pick(B,R,true);if(clear(L.B)||N(L.B)||M(L.B)>5||ex(L.B)||R.e+L.e===0)throw Error("helper");helperBranches++;maxEvents=Math.max(maxEvents,R.e+L.e)}}
 return {boards,branches,exceptions,helperBranches,maxEvents}
}
console.log(JSON.stringify(verify()));

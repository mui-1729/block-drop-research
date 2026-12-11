function verify(){
 const make=(n,rows)=>Array.from({length:n},(_,i)=>+(rows.includes(i)));
 function marks(b){let w=b.length,h=b[0].length,m=b.map(c=>c.map(()=>0));for(let i=0;i<w;i++)for(let y=0;y+4<=h;y++)if(b[i].slice(y,y+4).every(Boolean))for(let j=y;j<y+4;j++)m[i][j]=1;for(let i=0;i+4<=w;i++)for(let y=0;y<h;y++)if([0,1,2,3].every(j=>b[i+j][y]))for(let j=i;j<i+4;j++)m[j][y]=1;return m}
 function moves(b,t){let w=b.length,h=b[0].length,top=b.map(c=>c.lastIndexOf(1)+1),a=[];for(let [k,d] of t?[[3,1],[2,2]]:[[1,3],[2,2]])for(let i=0;i+k<=w;i++){let y=Math.max(...top.slice(i,i+k));if(y+d<=h)a.push({i,k,d,y,label:(k===1?"V":k===2?"S":"H")+(i+1)})}return a}
 function play(b,m){let c=b.map(a=>a.slice());for(let j=m.i;j<m.i+m.k;j++)for(let y=m.y;y<m.y+m.d;y++)c[j][y]=1;return c}
 let boards=0,transitionChecks=0,externalComponents=0;
 for(let n=7;n<=60;n++){let b=Array.from({length:n},(_,i)=>make(n,i<2?[n-7,n-6,n-5,n-3]:i===2?[n-7,n-6,n-4,n-3]:i>=6&&(i-6)%4===0?[0]:[n-1]));
  if(marks(b).some(c=>c.some(Boolean)))throw Error("initial");
  let O=[moves(b,0),moves(b,1)],loc=t=>O[t].filter(m=>m.i<3);
  if(loc(0).map(m=>m.label).join()!=="S1,S2"||loc(1).map(m=>m.label).join()!=="H1,S1,S2")throw Error("root options");
  for(let t=0;t<2;t++)for(let m of O[t])if(m.i>=3){if(t!==0||m.k!==1||(m.i-6)%4!==0)throw Error("outside");externalComponents++}
  let A=play(b,loc(1).find(m=>m.label==="H1")),B=play(b,loc(1).find(m=>m.label==="S1"));
  if([A,B].some(b=>marks(b).some(c=>c.some(Boolean))))throw Error("clear");
  const label=b=>b.slice(0,3).map(c=>Math.min(4,c.reduce((a,x)=>a+x,0))).join();
  if(label(A)!==label(B)||label(A)!=="4,4,4")throw Error("label");
  if(moves(A,0).some(m=>m.i<3)||moves(B,0).some(m=>m.i<3)||moves(B,1).some(m=>m.i<3))throw Error("terminal");
  let r=moves(A,1).filter(m=>m.i<3);
  if(r.length!==1||r[0].label!=="H1"||!marks(play(A,r[0])).some(c=>c.some(Boolean)))throw Error("exit");
  boards++;transitionChecks+=3;
 }
 return {boards,transitionChecks,externalComponents}
}
console.log(JSON.stringify(verify()));

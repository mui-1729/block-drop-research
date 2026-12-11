function verify(){
 let seed=518293;function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n}
 const pack=(c,h)=>c.map(n=>Array.from({length:h},(_,i)=>+(i<n)));
 const count=a=>a.reduce((s,x)=>s+x,0);
 function marks(b){const w=b.length,h=b[0].length,m=b.map(c=>c.map(()=>0));for(let i=0;i<w;i++)for(let y=0;y+4<=h;y++)if(b[i].slice(y,y+4).every(Boolean))for(let j=y;j<y+4;j++)m[i][j]=1;for(let i=0;i+4<=w;i++)for(let y=0;y<h;y++)if([0,1,2,3].every(j=>b[i+j][y]))for(let j=i;j<i+4;j++)m[j][y]=1;return m}
 function compactD(c){return c.map((v,i)=>{if(v>=4)return 0;let m=0;for(let j=Math.max(0,i-3);j<=Math.min(i,c.length-4);j++)m=Math.max(m,Math.min(...c.slice(j,j+4)));return v-m})}
 let boards=0,moves=0,clearMoves=0,nonclearMoves=0,saturated=0,second=0,maxOld=0,capChecks=0;
 function audit(b){let h=b[0].length,w=b.length,p=b.map(count),q=p.map(v=>Math.min(v,7));if(marks(b).some(c=>c.some(Boolean)))throw Error("unstable sample");boards++;
 let top=b.map(c=>c.lastIndexOf(1)+1);
 for(let [k,d] of [[1,3],[2,2],[3,1]])for(let i=0;i+k<=w;i++){let y=Math.max(...top.slice(i,i+k));if(y+d>h)continue;let a=b.map(c=>c.slice());for(let j=i;j<i+k;j++)for(let t=y;t<y+d;t++)a[j][t]=1;moves++;
 let m=marks(a),del=m.map(count),inc=b.map((_,j)=>+(i<=j&&j<i+k)*d);
 if(!del.some(Boolean)){nonclearMoves++;for(let j=0;j<w;j++)if(Math.min(q[j]+inc[j],7)!==Math.min(count(a[j]),7))throw Error("no-clear");continue}
 clearMoves++;let c=a.map((v,j)=>count(v)-del[j]);let c4=c.map(v=>Math.min(v,4)),fromq=q.map((v,j)=>v===7?4:Math.min(4,v+inc[j]-del[j]));
 for(let j=0;j<w;j++){let old=b[j].reduce((s,x,t)=>s+(x&&m[j][t]?1:0),0);maxOld=Math.max(maxOld,old);if(old>3)throw Error("old removal");if(q[j]===7)saturated++;if(c4[j]!==fromq[j])throw Error("cap7");capChecks++}
 const d0=compactD(c),d1=compactD(fromq),m2=marks(pack(c,h)),actual=c.map((v,j)=>v-count(m2[j]));
 if(d0.join()!==d1.join()||d0.join()!==actual.join())throw Error("D");let signal=c.join()!==d0.join(),signal4=fromq.join()!==d1.join();if(signal!==signal4)throw Error("signal");if(signal)second++;
 }
 }
 for(let trial=0;trial<5000;trial++){let h=4+rand(47),w=2+rand(14),b=Array.from({length:w},()=>Array(h).fill(0));let ceiling=b.map(()=>rand(h+1));for(let y=0;y<h;y++)for(let i=0;i<w;i++){if(y>=ceiling[i]||rand(100)>=70)continue;if(y>=3&&b[i].slice(y-3,y).every(Boolean))continue;if(i>=3&&[1,2,3].every(d=>b[i-d][y]))continue;b[i][y]=1}audit(b)}
 const B=[[1,0,0,0,0,0],[1,1,0,0,1,1]],B2=[[1,0,0,0,0,0],[1,1,0,1,1,1]];audit(B);audit(B2);
 const mask=(h,rows)=>Array.from({length:h},(_,i)=>+rows.includes(i));
 audit([mask(9,[]),mask(9,[0,1,2,4,5,8]),mask(9,[0,1,2]),mask(9,[0,1,2])]);
 audit([mask(9,[]),mask(9,[0,1,2,4,5,7,8]),mask(9,[0,1,2]),mask(9,[0,1,2])]);
 return {boards,moves,clearMoves,nonclearMoves,saturated,second,maxOld,capChecks}
}
console.log(JSON.stringify(verify()));

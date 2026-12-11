function verify(){
 const pack=n=>Array.from({length:4},(_,i)=>+(i<n)), types=[[0,0],[2,2],[0,2],[0,3]];
 const key=a=>a.map(c=>c.join("")).sort().join("/");
 function clear(a,r){while(r){const m=a.map(c=>c.map(v=>v.every(Boolean)));if(!m.some(c=>c.some(Boolean)))break;a=a.map((c,i)=>c.map((v,j)=>pack(m[i][j]?0:v.reduce((s,x)=>s+x,0))));r--}return [a,r]}
 const memo=new Map();function win(a,r,t){a=a.filter(c=>c.some(v=>v.lastIndexOf(1)+1<=1)||c.every(v=>v.lastIndexOf(1)+1<=2)||c.some(v=>v.every(Boolean)&&r>0)); // Do not drop any live or potentially clearing state; terminal compact types unaffected by external compaction.
 const k=a.map(key).sort().join(":")+";"+r+";"+t;if(memo.has(k))return memo.get(k);let v=false;for(let i=0;i<a.length&&!v;i++)for(const [j,w,d] of t?[[0,2,2]]:[[0,1,3],[1,1,3],[0,2,2]]){const y=Math.max(...a[i].slice(j,j+w).map(c=>c.lastIndexOf(1)+1));if(y+d>4)continue;const b=a.map(c=>c.map(x=>x.slice()));for(let x=j;x<j+w;x++)for(let p=y;p<y+d;p++)b[i][x][p]=1;const [c,s]=clear(b,r);if(!win(c,s,1-t)){v=true;break}}memo.set(k,v);return v}
 function outcome(e,q,u,p,r){if(p||e>=2)return"L";let odd=(q+u)%2;if(e===1)return (r===0?odd:!u&&q%2)?"N":"L";if(!q)return u===0?"P":r>=u?"L":(u+r)%2?"N":"P";if(!r)return odd?"N":"P";if(!u)return q%2?"L":"P";if(r===1)return odd?"L":"N";return"L"}
 function label(e,q,u,p,r){if(!r){if(p||e>=2)return"A";return `Z${e}.${(q+u)%2}`}if(p||e>=2||e&&u||r>=2&&q&&u)return"A";if(e)return "B"+q%2;if(q)return u?"D"+(q+u)%2:"C"+q%2;return "U"+(u<=r?u:u%2?"O":"E")}
 const plus=(a,b)=>a.map((v,i)=>v+b[i]);let boards=0,compose=0,distinguish=0;
 for(let e=0;e<=2;e++)for(let q=0;q<=2;q++)for(let u=0;u<=2;u++)for(let p=0;p<=1;p++)for(let r=0;r<=6;r++){let a=[e,q,u,p].flatMap((v,i)=>Array.from({length:v},()=>types[i].map(pack)));let got=["P","R","L","N"][2*win(a,r,0)+win(a,r,1)];if(got!==outcome(e,q,u,p,r))throw Error("outcome "+[e,q,u,p,r,got]);boards++}
 const counts=[];
 for(let r=0;r<=8;r++){let all=[];for(let e=0;e<=2;e++)for(let q=0;q<=3;q++)for(let u=0;u<=r+5;u++)for(let p=0;p<=1;p++)all.push([e,q,u,p]);const reps=new Map();for(const a of all)reps.set(label(...a,r),a);let K=reps.size;if(K!==(r===0?5:r===1?11:r+8))throw Error("count "+r+" "+K);counts.push(K);
 for(const a of all)for(const b of reps.values()){const x=reps.get(label(...a,r));if(label(...plus(a,b),r)!==label(...plus(x,b),r)||outcome(...a,r)!==outcome(...x,r))throw Error("congruence");compose++}
 const rr=[...reps.values()];for(let i=0;i<K;i++)for(let j=i+1;j<K;j++){if(!rr.some(c=>outcome(...plus(rr[i],c),r)!==outcome(...plus(rr[j],c),r)))throw Error("distinguish "+r+" "+rr[i]+" "+rr[j]);distinguish++}}
 return {boards,compose,distinguish,counts,memo:memo.size};
}
console.log(JSON.stringify(verify()));

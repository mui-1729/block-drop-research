function run(n,R){
 const base=2**n,p=Array.from({length:n},(_,i)=>base**i),low=h=>2**h-1,ht=x=>x?32-Math.clz32(x):0,pc=x=>{let v=0;while(x){x&=x-1;v++}return v}, enc=a=>a.reduce((s,v,i)=>s+v*p[i],0),dec=b=>p.map(v=>Math.floor(b/v)%base),can=b=>Math.min(b,enc(dec(b).reverse())),pack=a=>enc(a.map(low));
 const mm=new Map();function moves(b,t){let k=b*2+t;if(mm.has(k))return mm.get(k);let a=dec(b),h=a.map(ht),out=[];for(const [w,d] of t?[[2,2],[3,1]]:[[1,3],[2,2]])for(let i=0;i+w<=n;i++){let y=Math.max(...h.slice(i,i+w));if(y+d>n)continue;let z=a.slice();for(let j=i;j<i+w;j++)z[j]|=low(d)<<y;let seq=[enc(z)];while(true){let m=z.map(v=>{let s=0;for(let k=0;k<=n-4;k++)if((v&(15<<k))===(15<<k))s|=15<<k;return s});for(let j=0;j<=n-4;j++){let v=z.slice(j,j+4).reduce((x,y)=>x&y);for(let k=j;k<j+4;k++)m[k]|=v}if(!m.some(Boolean))break;z=z.map((v,j)=>low(pc(v&~m[j])));seq.push(enc(z));}out.push(seq)}mm.set(k,out);return out}
 const memo=new Map();function win(b,t,r){if(!r)b=pack(dec(b).map(ht));b=can(b);let k=(r*base**n+b)*2+t;if(memo.has(k))return memo.get(k);let v=t===1;for(const s of moves(b,t)){let d=Math.min(r,s.length-1);if(win(s[d],1-t,r-d)===(t===0)){v=t===0;break}}memo.set(k,v);return v}
 const S=[];for(let i=0;i<4**n;i++){let a=Array.from({length:n},(_,j)=>(i>>(2*j))&3);if(a.some((_,j)=>j+4<=n&&a.slice(j,j+4).every(Boolean)))continue;let b=pack(a);if(b===can(b))S.push(b)}let W=[];
 for(let r=0;r<=R;r++)W.push(S.flatMap(b=>[win(b,0,r),win(b,1,r)]));
 const pair=r=>W[r].concat(W[r-1]), le=(a,b)=>a.every((v,i)=>!v||b[i]);let comparisons=[];for(let d of [1,2]){for(let r=1;r+d<=R;r++){let a=pair(r),b=pair(r+d);if(le(a,b)||le(b,a)){comparisons.push({d,r,direction:le(a,b)?le(b,a)?"equal":"up":"down",dif:a.filter((v,i)=>v!==b[i]).length});break}}}
 return {n,states:S.length,counts:W.map(a=>a.filter(Boolean).length),comparisons,memo:memo.size}
}
console.log(JSON.stringify([run(4,12),run(5,8)],null,2));

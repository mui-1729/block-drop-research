function verify(){
 const n=4,top=x=>x?32-Math.clz32(x):0,pc=x=>{let t=0;while(x){x&=x-1;t++}return t},low=h=>(1<<h)-1;
 function clear(b){let d=b.map(x=>{let y=x&(x>>1)&(x>>2)&(x>>3);return y|y<<1|y<<2|y<<3});for(let i=0;i<=n-4;i++){let y=b[i]&b[i+1]&b[i+2]&b[i+3];for(let j=i;j<i+4;j++)d[j]|=y}return d.some(Boolean)?b.map((x,i)=>low(pc(x&~d[i]))):null}
 const F=[],ids=new Map();function form(L=[],R=[]){L=[...new Set(L)].sort((a,b)=>a-b);R=[...new Set(R)].sort((a,b)=>a-b);let k=L+"|"+R;if(!ids.has(k)){ids.set(k,F.length);F.push([L,R])}return ids.get(k)}
 const zero=form(),star=form([zero],[zero]),up=form([zero],[star]),down=form([star],[zero]);
 const memo=new Map();function game(b,r){if(!r)b=b.map(x=>low(top(x)));let s=b.join(),t=b.slice().reverse().join();if(s>t){b=b.slice().reverse();s=t}let k=s+":"+r;if(memo.has(k))return memo.get(k);let L=[],R=[];for(let [p,w,d] of [[0,1,3],[2,2,2],[1,3,1]])for(let i=0;i+w<=n;i++){let y=Math.max(...b.slice(i,i+w).map(top));if(y+d>n)continue;let c=b.slice(),q=r;for(let j=i;j<i+w;j++)c[j]|=low(d)<<y;let a;while(q&&(a=clear(c))){c=a;q--}let g=game(c,q);if(p!==1)L.push(g);if(p!==0)R.push(g)}let v=form(L,R);memo.set(k,v);return v}
 const addm=new Map();function add(a,b){if(a===zero)return b;if(b===zero)return a;if(a>b)return add(b,a);let k=a+","+b;if(addm.has(k))return addm.get(k);let c=form([...F[a][0].map(x=>add(x,b)),...F[b][0].map(x=>add(a,x))],[...F[a][1].map(x=>add(x,b)),...F[b][1].map(x=>add(a,x))]);addm.set(k,c);return c}
 const inc=a=>a===-1?-1:a+1;
 function solve(A0,A1,B0,B1){let X=A0===-1||B1===-1?A0:B0===-1?Math.max(A0,Math.min(B1+1,A1+2)):Math.max(A0,Math.min(B1+1,Math.max(A1+2,B0+3)));let Z=Math.min(B0,X+1),Y=Math.max(A1,inc(Z)),W=Math.min(B1,X,Y+1);return [X,Y,Z,W]}
 const prof=[[],[]],tau=[];
 function profile(a,rev){if(prof[rev][a])return prof[rev][a];let L=F[a][rev],R=F[a][1-rev],ls=L.map(x=>profile(x,rev)),rs=R.map(x=>profile(x,rev)),A=[-1,-1],B=[Infinity,Infinity];for(let j=0;j<2;j++){for(let t of ls)A[j]=Math.max(A[j],t[j+2]);for(let t of rs)B[j]=Math.min(B[j],t[j])}return prof[rev][a]=solve(...A,...B)}
 function cut(a){if(tau[a])return tau[a];let p=profile(a,0),q=profile(a,1);return tau[a]=p.map((v,i)=>v>=0?-v:q[(i+2)%4]+1)}
 const cm=new Map();let rejected=0,certified=0;
 function le(a,b){if(a===b)return true;let A=cut(a),B=cut(b);if(A.some((v,i)=>v<B[i])){rejected++;return false}for(let j=0;j<2;j++){if(B[j+2]<A[j]){certified++;return true}}let k=a*1000000+b;if(cm.has(k))return cm.get(k);let v=!F[a][0].some(x=>le(b,x))&&!F[b][1].some(x=>le(x,a));cm.set(k,v);return v}
 function rel(a,b){let x=le(a,b),y=le(b,a);return x?y?"=":"<":y?">":"||"}
 let G=Array.from({length:41},(_,r)=>game([0,0,0,0],r));let results=[];
 for(let r=12;r<=38;r++){let s1=rel(G[r+1],add(G[r],down)),s2=rel(G[r+2],add(add(G[r],down),down));let adj=rel(G[r+1],G[r]);results.push({r,adj,s1,s2,cut:cut(G[r])});if(cm.size>5000000)cm.clear()}
 const raw=new Map();function plain(a,b){if(a===b)return true;let k=a*1000000+b;if(raw.has(k))return raw.get(k);let v=!F[a][0].some(x=>plain(b,x))&&!F[b][1].some(x=>plain(x,a));raw.set(k,v);return v}
 let checks=0;
 for(let r=0;r<=7;r++)for(let s=0;s<=7;s++){for(let [a,b] of [[G[r],G[s]],[add(G[r],down),G[s]]]){if(le(a,b)!==plain(a,b)||le(b,a)!==plain(b,a))throw Error("direct");checks+=2}}
 const wm=new Map();function win(a,m,e,p,rev){let k=[a,m,e,p,rev].join();if(wm.has(k))return wm.get(k);let vals=F[a][p===0?rev:1-rev].map(x=>win(x,m,e,1-p,rev));if(m)vals.push(win(a,m-1,e^(p===0?1:0),1-p,rev));if(e)vals.push(win(a,m,0,1-p,rev));let v=p===0?vals.some(Boolean):vals.every(Boolean);wm.set(k,v);return v}
 let profileChecks=0;for(let r=0;r<=16;r++)for(let m=0;m<=10;m++)for(let e=0;e<=1;e++)for(let p=0;p<=1;p++)for(let rev=0;rev<=1;rev++){if(win(G[r],m,e,p,rev)!==(m<=profile(G[r],rev)[p*2+e]))throw Error("threshold");profileChecks++}
 if(F.length>=1000000)throw Error("key");
 return {results,forms:F.length,positions:memo.size,comparisons:cm.size,rejected,certified,plainChecks:checks,plainMemo:raw.size,profileChecks,profileMemo:wm.size};
}
console.log(JSON.stringify(verify(),null,2));

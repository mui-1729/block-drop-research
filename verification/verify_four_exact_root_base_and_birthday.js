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

 const canMemo=new Map(),rankMemo=new Map();
 function rank(a){if(!rankMemo.has(a))rankMemo.set(a,1+Math.max(-1,...F[a].flat().map(rank)));return rankMemo.get(a)}
 function canonical(a){if(canMemo.has(a))return canMemo.get(a);
 let L=[...new Set(F[a][0].map(canonical))],R=[...new Set(F[a][1].map(canonical))];
 const dom=(A,p)=>A.filter((x,i)=>!A.some((y,j)=>i!==j&&(p?le(y,x):le(x,y))&&(!(p?le(x,y):le(y,x))||j<i)));
 while(true){L=dom(L,0);R=dom(R,1);let changed=false;
 for(let i=0;i<L.length;i++){let t=F[L[i]][1].find(y=>le(y,a));if(t!==undefined){L=[...new Set([...L.slice(0,i),...L.slice(i+1),...F[t][0]])];changed=true;break}}
 if(changed)continue;
 for(let i=0;i<R.length;i++){let t=F[R[i]][0].find(y=>le(a,y));if(t!==undefined){R=[...new Set([...R.slice(0,i),...R.slice(i+1),...F[t][1]])];changed=true;break}}
 if(!changed)break;
 }
 let b=form(L,R);if(!le(a,b)||!le(b,a))throw Error("canonical changed value");canMemo.set(a,b);canMemo.set(b,b);return b;
 }

 const empty=[0,0,0,0],G24=canonical(game(empty,24)),G25=canonical(game(empty,25));
 if(rank(G24)!==48||rank(G25)!==55)throw Error("base birthday");
 const all=new Set();function collect(a){if(all.has(a))return;all.add(a);F[a].flat().forEach(collect)}collect(G24);collect(G25);
 let ns=[...all].sort((a,b)=>rank(a)-rank(b)||a-b),map=new Map(ns.map((a,i)=>[a,i]));
 const base={encoding:"bottom-up canonical Conway DAG; L and R are node indices; birthday is canonical",roots:{"24":map.get(G24),"25":map.get(G25)},nodes:ns.map(a=>({L:F[a][0].map(x=>map.get(x)),R:F[a][1].map(x=>map.get(x)),birthday:rank(a)}))};
 function audit(b){let [L,R]=F[b];for(let i=0;i<L.length;i++){if(L.some((x,j)=>j!==i&&le(L[i],x)))throw Error("left dominance");if(F[L[i]][1].some(x=>le(x,b)))throw Error("left reversible")}for(let i=0;i<R.length;i++){if(R.some((x,j)=>j!==i&&le(x,R[i])))throw Error("right dominance");if(F[R[i]][0].some(x=>le(b,x)))throw Error("right reversible")}}
 for(let a of ns)audit(a);
 const wrap=a=>form([a],[zero]),roots={24:G24,25:G25},rows=[];
 function formula(r){let e=r%2,k=(r-24-e)/2;return 48+7*e+7*Math.floor(k/3)+2*(k%3)+Number(k%3===2)}
 for(let r=24;r<=100;r++){
 if(r>=26){let x=roots[r-2],a=F[x][0][0];if(F[x][0].length!==1||F[x][1].join()!==String(zero))throw Error("previous root");let p=r%6<=3?x:form([a],[x]);audit(p);let y=wrap(p);audit(y);roots[r]=wrap(y);audit(roots[r])}
 let x=roots[r];if(rank(x)!==formula(r))throw Error("birthday "+r);
 if(r<=40){let g=game(empty,r);if(!le(x,g)||!le(g,x))throw Error("root comparison "+r)}
 rows.push({r,birthday:rank(x),checkedAgainstBoard:r<=40});
 }
 return {base,baseNodes:ns.length,rows,forms:F.length,comparisons:cm.size,baseAudits:ns.length};
}
console.log(JSON.stringify(verify(),null,2));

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
 let G=Array.from({length:41},(_,r)=>game([0,0,0,0],r)),U=[zero];for(let i=1;i<=30;i++)U.push(canonical(add(U[i-1],up)));
 const negOne=form([],[zero]),wrap=a=>form([a],[zero]);
 let rows=[],ranks=[],certChecks=0,canonicalChecks=0;
 for(let r=15;r<=40;r++){
 let g=G[r],v=game([0,0,0,7],r),v2=game([0,7,0,0],r),p=game([3,3,0,7],r);
 let row={r,root:rel(g,wrap(v)),vP:rel(v,wrap(p)),pG:rel(p,G[r-2]),gF2:rel(g,wrap(wrap(G[r-2]))),v1v2:rel(v,v2)};
 if(r>=16&&(row.root!=="="||row.v1v2!==">"))throw Error("root shape");
 for(let b of [[7,7,4,0],[4,7,7,0],[3,7,4,4]]){if(rel(game(b,r),negOne)!=="=")throw Error("negative one");certChecks++}
 if(rel(g,G[r-1])!=="<")throw Error("adjacent");
 let A=cut(g),M=new Map();function good(a){if(M.has(a))return M.get(a);let ok=cut(a)[2]<=0||F[a][0].some(x=>([0,1].some(i=>cut(x)[i+2]<A[i])||x===G[r-1])&&F[x][1].every(good));M.set(a,ok);return ok}
 if(!F[g][1].every(good))throw Error("right-reversal");row.reversalStates=M.size;rows.push(row);
 if(r<=30){let c=canonical(g),z=canonical(add(c,U[r-8]));if(F[c][1].length!==1||F[c][1][0]!==zero)throw Error("right zero");if(r>=16&&(F[c][0].length!==1||F[c][0][0]!==canonical(v)))throw Error("canonical left");ranks.push({r,g:rank(c),z:rank(z),leftCount:F[c][0].length,rightRank:rank(F[z][1][0]),rightCount:F[z][1].length});}
 }
 // Audit every produced canonical form, not just roots.
 for(let b of new Set(canMemo.values())){let [L,R]=F[b];for(let i=0;i<L.length;i++){if(L.some((x,j)=>j!==i&&le(L[i],x)))throw Error("left dominance");if(F[L[i]][1].some(x=>le(x,b)))throw Error("left reversible")}
 for(let i=0;i<R.length;i++){if(R.some((x,j)=>j!==i&&le(x,R[i])))throw Error("right dominance");if(F[R[i]][0].some(x=>le(b,x)))throw Error("right reversible")}canonicalChecks++}
 return {rows,ranks,certChecks,canonicalChecks,forms:F.length,positions:memo.size,comparisons:cm.size};
}
console.log(JSON.stringify(verify(),null,2));

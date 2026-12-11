function verify(){
const forms=[],ids=new Map();function f(L=[],R=[]){L=[...new Set(L)].sort((a,b)=>a-b);R=[...new Set(R)].sort((a,b)=>a-b);let k=L+"|"+R;if(!ids.has(k)){ids.set(k,forms.length);forms.push([L,R])}return ids.get(k)}
const z=f(),star=f([z],[z]),one=f([z]),two=f([one]),D=f([one],[star]),H=f([two],[z]);const I=[z,one,two];for(let i=3;i<=25;i++)I.push(f([I[i-1]]));
const lm=new Map();function le(a,b){if(a===b)return true;let k=a+","+b;if(!lm.has(k))lm.set(k,!forms[a][0].some(x=>le(b,x))&&!forms[b][1].some(x=>le(x,a)));return lm.get(k)}const eq=(a,b)=>le(a,b)&&le(b,a);
const am=new Map();function add(a,b){if(a>b)return add(b,a);if(a===z)return b;let k=a+","+b;if(!am.has(k))am.set(k,f([...forms[a][0].map(x=>add(x,b)),...forms[b][0].map(x=>add(x,a))],[...forms[a][1].map(x=>add(x,b)),...forms[b][1].map(x=>add(x,a))]));return am.get(k)}
function value(e,q,r){let k=Math.floor(e/4)*2,s=e%4,b=q%2;if(!r){let v=I[k];for(let i=0;i<s;i++)v=add(v,D);return add(v,b?star:z)}const a=[[z,one],[add(one,star),H],[two,one],[add(one,H),add(two,star)]];return add(I[k],a[s][b])}
const m=new Map();function abstract(e,q,r){let k=[e,q,r].join();if(m.has(k))return m.get(k);let L=[],R=[];if(e){let a=abstract(e-1,q+1,r);L.push(a,add(one,abstract(e-1,q,r)));R.push(a)}if(q){let a=r?abstract(e+1,q-1,r-1):abstract(e,q-1,r);L.push(a);R.push(a)}let v=f(L,R);m.set(k,v);return v}
let algebra=0;for(let e=0;e<=12;e++)for(let q=0;q<=8;q++)for(let r=0;r<=6;r++){if(!eq(abstract(e,q,r),value(e,q,r)))throw Error("abstract "+[e,q,r]);algebra++}
const pack=n=>Array.from({length:4},(_,i)=>+(i<n));const code=c=>c.map(x=>x.join("")).sort().join("/");
function clear(a,r){while(r){const m=a.map(c=>c.map(v=>v.every(Boolean)));if(!m.some(c=>c.some(Boolean)))break;a=a.map((c,i)=>c.map((v,j)=>pack(m[i][j]?0:v.reduce((s,x)=>s+x,0))));r--}return [a,r]}
const cm=new Map();function raw(a,r){a=a.filter(c=>c.some(v=>v.lastIndexOf(1)+1<=1)||c.every(v=>v.lastIndexOf(1)+1<=2));let k=a.map(code).sort().join(":")+";"+r;if(cm.has(k))return cm.get(k);let L=[],R=[];for(let i=0;i<a.length;i++)for(const [j,w,d] of [[0,1,3],[1,1,3],[0,2,2]]){let y=Math.max(...a[i].slice(j,j+w).map(c=>c.lastIndexOf(1)+1));if(y+d>4)continue;let b=a.map(c=>c.map(x=>x.slice()));for(let x=j;x<j+w;x++)for(let p=y;p<y+d;p++)b[i][x][p]=1;let [c,s]=clear(b,r),v=raw(c,s);L.push(v);if(w===2)R.push(v)}let v=f(L,R);cm.set(k,v);return v}
let cells=0;for(let e=0;e<=4;e++)for(let q=0;q<=4;q++)for(let r=0;r<=6;r++){let a=[...Array.from({length:e},()=>[pack(0),pack(0)]),...Array.from({length:q},()=>[pack(2),pack(2)])];if(!eq(raw(a,r),value(e,q,r)))throw Error("cells "+[e,q,r]);cells++}
if(!eq(add(D,D),add(one,star)))throw Error("D+D");
return {algebra,cells,forms:forms.length,abstractStates:m.size,cellStates:cm.size};
}
console.log(JSON.stringify(verify()));

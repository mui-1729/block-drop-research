function verify(){
 const forms=[], ids=new Map();
 function form(L=[],R=[]){let l=[...new Set(L)].sort((a,b)=>a-b),r=[...new Set(R)].sort((a,b)=>a-b),key=l.join(",")+"|"+r.join(",");if(!ids.has(key)){ids.set(key,forms.length);forms.push([l,r])}return ids.get(key)}
 const zero=form(),star=form([zero],[zero]),up=form([zero],[star]),S=[star];for(let j=1;j<=20;j++)S.push(form([zero],[S.at(-1)]));
 const lm=new Map();function le(a,b){if(a===b)return true;let k=a+","+b;if(lm.has(k))return lm.get(k);let v=!forms[a][0].some(x=>le(b,x))&&!forms[b][1].some(x=>le(x,a));lm.set(k,v);return v}
 const eq=(a,b)=>le(a,b)&&le(b,a);
 const am=new Map();function add(a,b){if(a>b)return add(b,a);if(a===zero)return b;let k=a+","+b;if(am.has(k))return am.get(k);let v=form([...forms[a][0].map(x=>add(x,b)),...forms[b][0].map(x=>add(a,x))],[...forms[a][1].map(x=>add(x,b)),...forms[b][1].map(x=>add(a,x))]);am.set(k,v);return v}
 const pack=n=>Array.from({length:4},(_,y)=>y<n?1:0);
 const code=c=>c.join("");
 function normalize(cs){return cs.map(a=>a.slice().sort((x,y)=>code(x).localeCompare(code(y)))).sort((a,b)=>a.map(code).join("").localeCompare(b.map(code).join("")))}
 function clear(cs,r){while(r){let marks=cs.map(a=>a.map(c=>c.every(Boolean)));if(!marks.some(a=>a.some(Boolean)))break;cs=cs.map((a,i)=>a.map((c,j)=>pack(marks[i][j]?0:c.reduce((s,x)=>s+x,0))));r--}return [cs,r]}
 const bm=new Map();
 function raw(cs,r){cs=normalize(cs);let key=cs.map(a=>a.map(code).join("")).join(":")+";"+r;if(bm.has(key))return bm.get(key);let L=[],R=[];for(let i=0;i<cs.length;i++){let a=cs[i],h=a.map(c=>c.lastIndexOf(1)+1);for(const [j,k,d] of [[0,1,3],[1,1,3],[0,2,2]]){let y=Math.max(...h.slice(j,j+k));if(y+d>4)continue;let q=cs.map(a=>a.map(c=>c.slice()));for(let x=j;x<j+k;x++)for(let p=y;p<y+d;p++)q[i][x][p]=1;let [b,s]=clear(q,r),v=raw(b,s);L.push(v);if(k===2)R.push(v)}}let v=form(L,R);bm.set(key,v);return v}
 function expected(k,r){if(k===0)return zero;return r<k?((k+r)%2?star:zero):S[r-k+1]}
 let values=0,ups=0,monoid=0,distinguish=0;
 for(let k=0;k<=5;k++)for(let r=0;r<=10;r++){let a=Array.from({length:k},()=>[pack(0),pack(2)]);if(!eq(raw(a,r),expected(k,r)))throw Error("board "+k+","+r);values++}
 let v=zero;for(let j=0;j<=20;j++){if(!eq(S[j],add(v,j%2===0?star:zero)))throw Error("up "+j);v=add(v,up);ups++}
 function label(k,r){return r===0?k%2===0?"E":"O":k<=r?k:k%2===0?"E":"O"}
 function parity(a){return typeof a==="number"?a%2:a==="O"?1:0}
 function combine(a,b,r){if(typeof a==="number"&&typeof b==="number")return label(a+b,r);return parity(a)^parity(b)?"O":"E"}
 function outcome(k,r){if(k===0)return "P";if(r>=k)return "L";return (k+r)%2?"N":"P"}
 for(let r=0;r<=10;r++){for(let k=0;k<=40;k++)for(let l=0;l<=40;l++){if(combine(label(k,r),label(l,r),r)!==label(k+l,r))throw Error("monoid");monoid++}
 let reps=[...new Map(Array.from({length:r+3},(_,k)=>[label(k,r),k])).values()];for(let i=0;i<reps.length;i++)for(let j=i+1;j<reps.length;j++){if(!Array.from({length:r+1},(_,c)=>c).some(c=>outcome(reps[i]+c,r)!==outcome(reps[j]+c,r)))throw Error("context");distinguish++}}
 return {values,ups,monoid,distinguish,rawStates:bm.size,forms:forms.length};
}
console.log(JSON.stringify(verify()));

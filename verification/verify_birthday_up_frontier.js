function verify(){
 const forms=[],ids=new Map(),ranks=[];
 function form(L=[],R=[]){L=[...new Set(L)].sort((a,b)=>a-b);R=[...new Set(R)].sort((a,b)=>a-b);let k=L+"|"+R;if(!ids.has(k)){ids.set(k,forms.length);forms.push([L,R]);ranks.push(Math.max(-1,...L.map(x=>ranks[x]),...R.map(x=>ranks[x]))+1)}return ids.get(k)}
 const z=form(),star=form([z],[z]),up=form([z],[star]),us=form([z,star],[z]);
 const cmp=new Map();function le(a,b){if(a===b)return true;let k=a+","+b;if(cmp.has(k))return cmp.get(k);let v=!forms[a][0].some(x=>le(b,x))&&!forms[b][1].some(x=>le(x,a));cmp.set(k,v);return v}
 const addmemo=new Map();function add(a,b){if(a===z)return b;if(b===z)return a;if(a>b)return add(b,a);let k=a+","+b;if(addmemo.has(k))return addmemo.get(k);let v=form([...forms[a][0].map(x=>add(x,b)),...forms[b][0].map(x=>add(a,x))],[...forms[a][1].map(x=>add(x,b)),...forms[b][1].map(x=>add(a,x))]);addmemo.set(k,v);return v}
 const U=[z,up],V=[star,us];for(let j=2;j<=10;j++){U.push(form([z],[V[j-1]]));V.push(form([z],[U[j-1]]))}
 let chainChecks=0;for(let j=0;j<=8;j++){if(!le(add(U[j],star),V[j])||!le(V[j],add(U[j],star)))throw Error("star");if(j&&(!le(add(U[j-1],up),U[j])||!le(U[j],add(U[j-1],up))))throw Error("up");if(ranks[U[j]]!==(j===0?0:j+1)||ranks[V[j]]!==j+1)throw Error("rank");if(le(U[j],V[j])||le(V[j],U[j]))throw Error("incomparable");chainChecks+=4}
 const aMemo=new Map(),pMemo=new Map();
 function p(a){if(!pMemo.has(a))pMemo.set(a,!le(a,z)&&forms[a][1].every(x=>!small(x)));return pMemo.get(a)}
 function small(a){if(!aMemo.has(a))aMemo.set(a,!p(a)&&forms[a][0].every(x=>!p(x)));return aMemo.get(a)}
 const one=form([z]),dyadic=[one];for(let i=1;i<=12;i++)dyadic.push(form([z],[dyadic[i-1]]));
 let pool=[z],records=[];
 for(let day=1;day<=2;day++){let src=pool.slice(),sets=Array.from({length:1<<src.length},(_,m)=>src.filter((x,i)=>m>>i&1)),next=new Set();for(let L of sets)for(let R of sets)next.add(form(L,R));pool=[...next];records.push({day,size:pool.length})}
 let seed=22436;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed};
 for(let day=3;day<=8;day++){let src=pool.slice(),next=new Set(pool);for(let j=0;j<450;j++){let side=()=>Array.from({length:rand()%5},()=>src[rand()%src.length]);next.add(form(side(),side()))}pool=[...next];records.push({day,size:pool.length})}
 let tested=0,upper=0,lower=0,both=0,dyadicChecks=0,thresholdChecks=0;
 for(let g of pool){let b=ranks[g];if(b>8)continue;let A=small(g);if(A!==le(g,dyadic[12]))throw Error("dyadic classification "+g);dyadicChecks++;if(!A||!b)continue;let a=le(g,U[b-1]),c=le(g,V[b-1]);if(!a&&!c)throw Error("frontier "+g);upper+=+a;lower+=+c;both+=+(a&&c);tested++;
 for(let m=0;m<=b;m++){let gt=u=>le(u,g)&&!le(g,u);if((gt(U[m])||gt(V[m]))&&b<m+2)throw Error("single");if(gt(U[m])&&gt(V[m])&&b<m+3)throw Error("double");thresholdChecks+=2}
 }
 // Achievability for exact threshold and both sharp frontier points.
 for(let b=1;b<=9;b++)for(let g of [U[b-1],V[b-1]])if(!small(g)||ranks[g]>b)throw Error("frontier witness");
 for(let m=0;m<=7;m++){let g=U[m+2];if(!le(U[m],g)||le(g,U[m])||!le(V[m],g)||le(g,V[m])||ranks[g]!==m+3)throw Error("double sharp");}
 return {records,forms:forms.length,chainChecks,tested,upperPure:upper,upperStar:lower,both,dyadicChecks,thresholdChecks,comparisonMemo:cmp.size,seed:22436}
}
console.log(JSON.stringify(verify(),null,2));

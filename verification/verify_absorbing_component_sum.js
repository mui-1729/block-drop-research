function verify(){
 const low=n=>2**n-1,top=x=>x?32-Math.clz32(x):0;
 const vert=(x,h)=>{for(let j=0;j+4<=h;j++)if((x&(15<<j))===(15<<j))return true;return false};
 const horizontal=(b,i)=>Boolean(b[i]&b[i+1]&b[i+2]&b[i+3]);
 const stable=(b,h)=>!b.some(x=>vert(x,h))&&!b.some((_,i)=>i+4<=b.length&&horizontal(b,i));
 const types=[[[1,3],[2,2]],[[3,1],[2,2]]];
 function moves(b,h,t){let a=[];for(const [k,d] of types[t])for(let i=0;i+k<=b.length;i++){let y=Math.max(...b.slice(i,i+k).map(top));if(y+d<=h)a.push({i,k,d,y})}return a}
 function play(b,m){let c=b.slice();for(let j=m.i;j<m.i+m.k;j++)c[j]|=low(m.d)<<m.y;return c}
 function graph(b,h){let w=b.length,fs=types.map((_,t)=>moves(b,h,t)),U=Array(w).fill(false);for(const m of fs.flat())for(let i=m.i;i<m.i+m.k;i++)U[i]=true;
 let P=b.map((v,i)=>U[i]?v|(low(h)^low(top(v))):v),adj=Array.from({length:w},()=>new Set()),windows=[];
 function clique(a){for(const i of a)for(const j of a)adj[i].add(j)}
 for(const m of fs.flat())clique(Array.from({length:m.k},(_,j)=>m.i+j));
 for(let i=0;i+4<=w;i++)if(P[i]&P[i+1]&P[i+2]&P[i+3]){let a=[i,i+1,i+2,i+3].filter(j=>U[j]);if(a.length){clique(a);windows.push({i,a})}}
 let comps=[],labels=Array(w).fill(-1);for(let i=0;i<w;i++)if(U[i]&&labels[i]===-1){let C=[i],n=comps.length;labels[i]=n;for(let j=0;j<C.length;j++)for(const x of adj[C[j]])if(labels[x]===-1){labels[x]=n;C.push(x)}comps.push(C)}
 return {P,U,adj,labels,comps,fs,windows}
 }
 let seed=94217;function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>7)%n}
 let boards=0,splitBoards=0,comparisons=0,transitionChecks=0,refStates=0,clockStates=0,formsTotal=0,distinct=new Set();
 for(let trial=0;trial<16000&&boards<500;trial++){
  let h=4+rand(3),w=5+rand(4),b=Array.from({length:w},()=>rand(2**h));
  if(trial%2===0){let i=1+rand(w-4);b=Array.from({length:w},(_,j)=>j>=i&&j<i+3?2**(h-1)|(rand(2)?1:0):rand(2**(h-2)));if(h===4){for(let j=i;j<i+3;j++)b[j]=8}}
  if(!stable(b,h))continue;let G=graph(b,h),cap=b.reduce((s,v)=>s+h-top(v),0);
  if(cap>24||G.comps.length===0||G.comps.length===1&&trial%5!==0)continue;
  let bkey=[h,...b].join();if(distinct.has(bkey))continue;distinct.add(bkey);
  boards++;if(G.comps.length>1)splitBoards++;
  const nodes=[],ids=new Map();function form(L=[],R=[]){L=[...new Set(L)].sort((a,b)=>a-b);R=[...new Set(R)].sort((a,b)=>a-b);let key=L+"|"+R;if(!ids.has(key)){ids.set(key,nodes.length);nodes.push([L,R])}return ids.get(key)}
  const zero=form(),star=form([zero],[zero]),up=form([zero],[star]),one=form([zero]),minusOne=form([],[zero]),ext=[zero,star,one,minusOne,up],M=Math.floor(cap/3)+3;
  let plus=zero,minus=zero;for(let k=0;k<M;k++){plus=form([plus]);minus=form([],[minus])}
  const localMemo=new Map(),sumMemo=new Map(),refMemo=new Map(),checked=new Set();
  function loc(v,c,f){let key=[c,f,...v].join();if(localMemo.has(key))return localMemo.get(key);
   let B=b.slice();G.comps[c].forEach((j,k)=>B[j]=v[k]);let O=[[],[]];
   for(let t=0;t<2;t++)for(const m0 of G.fs[t])if(G.labels[m0.i]===c){
     let m={...m0,y:Math.max(...B.slice(m0.i,m0.i+m0.k).map(top))};if(m.y+m.d>h)continue;
     let a=play(B,m),clear=G.comps[c].some(j=>vert(a[j],h))||G.windows.some(J=>G.labels[J.a[0]]===c&&horizontal(a,J.i));
     O[t].push(clear?(f===0?plus:minus):loc(G.comps[c].map(j=>a[j]),c,f));
   }
   let id=form(...O);localMemo.set(key,id);return id
  }
  function sum(v,t){v=v.filter(x=>x!==zero).sort((a,b)=>a-b);let key=[t,...v].join();if(sumMemo.has(key))return sumMemo.get(key);let ans=false;for(let i=0;i<v.length&&!ans;i++)for(let x of nodes[v[i]][t]){let a=v.slice();a[i]=x;if(!sum(a,1-t)){ans=true;break}}sumMemo.set(key,ans);return ans}
  function ref(B,f,X,t){let key=[f,X,t,...B].join();if(refMemo.has(key))return refMemo.get(key);let ans=false;
   let checkKey=B.join();if(!checked.has(checkKey)){checked.add(checkKey);let H=graph(B,h);
    for(let i=0;i<w;i++)if(H.U[i]){if(!G.U[i]||(H.P[i]&~G.P[i]))throw Error("active/P");for(let j of H.adj[i])if(!G.adj[i].has(j))throw Error("edge")}
    for(let t=0;t<2;t++)for(let m of moves(B,h,t)){let a=play(B,m),c=G.labels[m.i];if(c<0||Array.from({length:m.k},(_,j)=>G.labels[m.i+j]).some(x=>x!==c))throw Error("foot");
     let local=G.comps[c].some(j=>vert(a[j],h))||G.windows.some(J=>G.labels[J.a[0]]===c&&horizontal(a,J.i));if(local===stable(a,h))throw Error("clear");transitionChecks++}}
   for(let m of moves(B,h,t)){let a=play(B,m);if(!stable(a,h)?t===f:!ref(a,f,X,1-t)){ans=true;break}}
   if(!ans)for(let x of nodes[X][t])if(!ref(B,f,x,1-t)){ans=true;break}
   refMemo.set(key,ans);return ans
  }
  for(let f=0;f<2;f++){let ls=G.comps.map((C,i)=>loc(C.map(j=>b[j]),i,f));for(let X of ext)for(let t=0;t<2;t++){if(sum([...ls,X],t)!==ref(b,f,X,t))throw Error("sum "+[b,h,f,X,t]);comparisons++}}
  refStates+=refMemo.size;clockStates+=sumMemo.size;formsTotal+=nodes.length;
 }
 if(boards<250||splitBoards<100)throw Error("insufficient sample "+[boards,splitBoards]);
 return {boards,splitBoards,comparisons,transitionChecks,refStates,clockStates,formsTotal}
}
console.log(JSON.stringify(verify()));

function verify(){
 let seed=451729;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed};
 const gcd=(a,b)=>b?gcd(b,a%b):a;
 let graphs=0,vertices=0,periodChecks=0,rangeChecks=0,cycleChecks=0,maxPeriod=0,largestTransient=0,maxDenom=0,zeroSlopes=0,nonintegral=0;
 for(let test=0;test<350;test++){
  const n=2+rand()%5,E=Array.from({length:n},()=>[]),a=Array.from({length:n},()=>rand()%12),b0=Array.from({length:n},()=>rand()%12),b1=Array.from({length:n},()=>rand()%12);
  for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(rand()%5<2)E[i].push({j,d:1+rand()%2,w:1+rand()%9});
  const slopes=Array.from({length:n},(_,v)=>{
   const reach=new Set([v]);for(let i of reach)for(let e of E[i])reach.add(e.j);
   let p=0,q=1;
   for(let s of reach){function dfs(x,seen,w,d){for(let e of E[x]){if(e.j===s){let u=w+e.w,t=d+e.d;if(u*q>p*t){p=u;q=t}cycleChecks++;}else if(!seen.has(e.j)){let z=new Set(seen);z.add(e.j);dfs(e.j,z,w+e.w,d+e.d)}}}dfs(s,new Set([s]),0,0)}
   let g=gcd(p,q);return [p/g,q/g];
  });
  const W=Math.max(0,...E.flat().map(e=>e.w)),B=Math.max(...a,...b0,...b1),F=[b0,b1];
  for(let r=2;r<=450;r++)F.push(E.map((es,i)=>Math.max(a[i],...es.map(e=>e.w+F[r-e.d][e.j]))));
  for(let i=0;i<n;i++){const [p,q]=slopes[i];zeroSlopes+=+(p===0);nonintegral+=+(q>1);maxDenom=Math.max(maxDenom,q);for(let r=0;r<F.length;r++){let z=q*F[r][i]-p*r;if(z < -4*q*n*W || z>q*((n-1)*W+B))throw Error("range");rangeChecks++}}
  const groups=new Map();slopes.forEach(([p,q],i)=>{let k=p+"/"+q;if(!groups.has(k))groups.set(k,[]);groups.get(k).push(i)});
  for(let [k,group] of groups){let [p,q]=k.split("/").map(Number),lastBad=1;
   for(let r=2;r<F.length;r++)for(let i of group){let v=Math.max(p===0?a[i]:-Infinity,...E[i].filter(e=>slopes[e.j][0]*q===p*slopes[e.j][1]).map(e=>e.w+F[r-e.d][e.j]));if(v!==F[r][i])lastBad=r}
   if(lastBad>300)throw Error("late transient");
   const key=r=>[r,r-1].flatMap(t=>group.map(i=>q*F[t][i]-p*t)).join(",");
   let seen=new Map(),repeat=null;
   for(let r=Math.max(2,lastBad+1);r<=400;r++){let z=key(r);if(seen.has(z)){repeat=[seen.get(z),r];break}seen.set(z,r)}
   if(!repeat)throw Error("no observed period");
   let [t,u]=repeat,P=u-t;maxPeriod=Math.max(maxPeriod,P);largestTransient=Math.max(largestTransient,t);
   for(let r=t;r+P<F.length;r++)for(let i of group){if(q*(F[r+P][i]-F[r][i])!==p*P)throw Error("period");periodChecks++}
  }
  graphs++;vertices+=n;
 }
 return {graphs,vertices,zeroSlopes,nonintegral,maxDenom,cycleChecks,rangeChecks,periodChecks,maxPeriod,largestTransient,seed:451729}
}
console.log(JSON.stringify(verify(),null,2));

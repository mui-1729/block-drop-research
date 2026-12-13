function verify(){
 const K=16,types=[{s:0,k:0},{s:1,k:0},{s:1,k:1},{s:-1,k:0},{s:-1,k:1}];
 function formula(T,k){
  let P=T.filter(x=>x.s===1),Q=T.filter(x=>x.s===-1),F=T.length-P.length-Q.length,x=P.reduce((v,t)=>v^t.k,0),d=0;
  if(!F&&Q.length===0)d=+(x!==k);
  else if(!F&&Q.length===1)d=+((x^k)===Q[0].k);
  return P.length-d;
 }
 function direct(T){let f=Array(K).fill(-Infinity);f[0]=0;for(let t of T){let g=Array(K).fill(-Infinity);for(let i=0;i<K;i++)for(let j=0;j<K;j++)g[i^j]=Math.max(g[i^j],f[i]+(j===t.k?t.s:0));f=g}return f}
 let families=0,checks=0,maxPenalty=0;
 function test(T){let f=direct(T);for(let k=0;k<K;k++){let a=formula(T,k);if(a!==f[k])throw Error(JSON.stringify({T,k,a,f:f[k]}));checks++;maxPenalty=Math.max(maxPenalty,T.filter(x=>x.s===1).length-a)}families++}
 function rec(T,n){if(T.length===n){test(T);return}for(let x of types)rec([...T,x],n)}
 for(let n=1;n<=5;n++)rec([],n);
 let seed=1729;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed};
 for(let i=0;i<1000;i++)test(Array.from({length:6+rnd()%25},()=>types[rnd()%types.length]));
 return {families,checks,maxPenalty,nimbers:K,seed:1729}
}
console.log(JSON.stringify(verify(),null,2));

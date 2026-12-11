function verify(){
  const low=n=>2**n-1,top=x=>x?32-Math.clz32(x):0;
  function stable(b,h){for(let x of b)for(let y=0;y+4<=h;y++)if((x&(15<<y))===(15<<y))return false;for(let i=0;i+4<=b.length;i++)if(b[i]&b[i+1]&b[i+2]&b[i+3])return false;return true}
  function moves(b,h,t){let out=[];for(const [k,d] of t===0?[[1,3],[2,2]]:[[3,1],[2,2]])for(let i=0;i+k<=b.length;i++){let y=Math.max(...b.slice(i,i+k).map(top));if(y+d>h)continue;let a=b.slice();for(let j=i;j<i+k;j++)a[j]|=low(d)<<y;out.push({i,k,d,s:y+d,a,clear:!stable(a,h)})}return out}
  function runs(b,p,k,ceil=false){let n=0,l=0;for(let x of [...b,-1]){if(x!==-1&&p(top(x)))l++;else{n+=ceil?Math.ceil(l/k):Math.floor(l/k);l=0}}return n}
  const rank=(b,h,f)=>f===0?runs(b,t=>t<=h-2,2)+runs(b,t=>t<h,3):runs(b,t=>t===0,2,true)+runs(b,t=>t<=h-2,2);
  function hard(b,h,t,m){if(m.clear)return false;if(t===1)return m.s>=h-1;if(m.k===2)return m.s>=h-1;return (m.i===0||top(b[m.i-1])>=4)&&(m.i===b.length-1||top(b[m.i+1])>=4)}
  let full=new Map(),small=new Map(),checked=0,prunes=0,descent=0,monotone=0;
  function ref(b,h,f,t){let k=[h,f,t,...b].join();if(full.has(k))return full.get(k);let v=moves(b,h,t).some(m=>m.clear?t===f:!ref(m.a,h,f,1-t));full.set(k,v);return v}
  // values in favorable-player coordinates, not side-to-move.
  function reduced(b,h,f,t){let key=[h,f,t,...b].join();if(small.has(key))return small.get(key);let v;if(t===f){v=moves(b,h,t).some(m=>m.clear||reduced(m.a,h,f,1-t))}else{v=moves(b,h,t).filter(m=>hard(b,h,t,m)).every(m=>reduced(m.a,h,f,1-t))}small.set(key,v);return v}
  // Explicit local rank and pruning checks on arbitrary stable states.
  let seed=19453;function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n}
  function audit(b,h){for(let f=0;f<2;f++)for(let t=0;t<2;t++){let v=ref(b,h,f,t);if(reduced(b,h,f,t)!==(t===f?v:!v))throw Error("outcome "+[b,h,f,t]);checked++;for(let m of moves(b,h,t)){if(m.clear)continue;if(rank(m.a,h,f)>rank(b,h,f))throw Error("monotonicity");monotone++;if(t!==f){if(hard(b,h,t,m)){if(rank(m.a,h,f)>=rank(b,h,f))throw Error("rank "+[b,h,f,t,m.i,m.k]);descent++}else{if(!moves(m.a,h,f).some(x=>x.clear))throw Error("prune "+[b,h,f,t,m.i,m.k]);prunes++}}}}}
  // stable all masks 2x5, 3x5 plus seeded samples at larger dimensions.
  let stableBoards=0;
  for(let w=2;w<=3;w++){let h=5;for(let z=0;z<2**(h*w);z++){let b=Array.from({length:w},(_,i)=>(z>>(h*i))&31);if(stable(b,h)){audit(b,h);stableBoards++}}}
  for(let z=0;z<1200;z++){let h=5+rand(5),w=2+rand(5),b=Array.from({length:w},()=>rand(2**h));if(!stable(b,h))continue;audit(b,h);stableBoards++}
  return {stableBoards,checked,prunes,descent,monotone,referenceStates:full.size,reducedStates:small.size}
}
console.log(JSON.stringify(verify()));

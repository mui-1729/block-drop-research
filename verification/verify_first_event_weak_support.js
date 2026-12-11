function verify(){
 const top=x=>x?32-Math.clz32(x):0,low=n=>2**n-1;
 function weak(b){return b.filter(v=>{let s=top(v);return !s||s===1||!(v&(1<<(s-2)))}).length}
 function stable(b,h){for(const x of b)for(let y=0;y+4<=h;y++)if((x&(15<<y))===(15<<y))return false;for(let i=0;i+4<=b.length;i++)if(b[i]&b[i+1]&b[i+2]&b[i+3])return false;return true}
 function moves(b,h,k,d){let a=[];for(let i=0;i+k<=b.length;i++){let y=Math.max(...b.slice(i,i+k).map(top));if(y+d>h)continue;let c=b.slice();for(let j=i;j<i+k;j++)c[j]|=low(d)<<y;a.push(c)}return a}
 const memo=new Map();
 // Both players' options admitted; stronger than alternating legal turn sequences.
 function maxSafe(b,h){let key=[h,...b].join();if(memo.has(key))return memo.get(key);let n=0;for(const [k,d] of [[1,3],[2,2]])for(const c of moves(b,h,k,d))if(stable(c,h))n=Math.max(n,1+maxSafe(c,h));memo.set(key,n);return n}
 let boards=0,vertical=0,square=0,horizontal=0,depth=0,tight=0;
 function audit(b,h){if(!stable(b,h))return;boards++;let a=weak(b);for(const [k,d] of [[1,3],[2,2],[3,1]])for(const c of moves(b,h,k,d)){if(!stable(c,h))continue;const v=weak(c)-a;if(k===3){if(v>2)throw Error("H");horizontal++}else{if(v>=0)throw Error("V/S");if(k===1)vertical++;else square++}}
 if(!moves(b,h,3,1).length){const d=maxSafe(b,h);if(d>a)throw Error("depth");depth++;if(d===a)tight++}}
 for(let w=1;w<=3;w++){const h=5;for(let z=0;z<2**(h*w);z++)audit(Array.from({length:w},(_,i)=>(z>>(h*i))&31),h)}
 let seed=7523;function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n}
 for(let t=0;t<2500;t++){let w=2+rand(7),h=3+rand(8),b=Array.from({length:w},()=>rand(2**h));audit(b,h)}
 return {boards,vertical,square,horizontal,depth,tight,memo:memo.size}
}
console.log(JSON.stringify(verify()));

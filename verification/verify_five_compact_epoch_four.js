// Independent cell-grid verification only.
const n=5, pack=c=>Array.from({length:n},(_,y)=>+(y<c));
function stable(B){for(let x=0;x<n;x++)for(let y=0;y<n;y++){if(x<=1&&[0,1,2,3].every(j=>B[x+j][y]))return false;if(y<=1&&[0,1,2,3].every(j=>B[x][y+j]))return false}return true}
function moves(B,t){let a=[];for(let [k,d] of t?[[3,1],[2,2]]:[[1,3],[2,2]])for(let i=0;i+k<=n;i++){let y=Math.max(...B.slice(i,i+k).map(c=>c.lastIndexOf(1)+1));if(y+d>n)continue;let C=B.map(c=>c.slice());for(let j=i;j<i+k;j++)for(let z=y;z<y+d;z++)C[j][z]=1;if(stable(C))a.push(C)}return a}
const memo=new Map();function depth(B,t){let k=B.map(c=>c.join("")).join("/")+";"+t;if(memo.has(k))return memo.get(k);let d=0;for(let C of moves(B,t))d=Math.max(d,1+depth(C,1-t));memo.set(k,d);return d}
let count=0,hist=[0,0,0,0,0],sample=null;
for(let i=0;i<4**n;i++){let c=Array.from({length:n},(_,j)=>(i>>(2*j))&3),B=c.map(pack);if(!stable(B))continue;count++;for(let t=0;t<2;t++){let d=depth(B,t);if(d>4)throw Error(JSON.stringify({c,t,d}));hist[d]++;if(d===4&&!sample){let C=B,s=t,p=[];for(let j=0;j<4;j++){let a=moves(C,s).find(a=>depth(a,1-s)===3-j);p.push(a.map(c=>c.reduce((s,v,j)=>s+v*(1<<j),0)));C=a;s=1-s}sample={c,t,path:p}}}}
let closure=[0,0,0,0,0];for(let d of memo.values())closure[d]++;
console.log(JSON.stringify({compact:count,compactHandHist:hist,closure: memo.size,closureHist:closure,sample}));

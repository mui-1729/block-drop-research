// Run with node verification/seven_split_budget_audit.cjs
const fs = require('node:fs');
const path = require('node:path');
function three(x){
 const [a,c,e]=x,m=Math.min(...x);
 if(m===3||m===7)return a===m&&e===m?(m+1)/4:Infinity;
 if(m!==4)return Infinity;
 return [1,1,Infinity,Infinity][Math.max(Math.min(a,c),Math.min(c,e))-4];
}
function four(x){
 let [a,b,c,d]=x,m=Math.min(...x);
 if(m===1){
  if(b===1&&c===1)return a>=3&&d>=3?0:Infinity;
  if(c===1)return four([d,c,b,a]);
  if(b===1){
   if(a<3||d<3)return Infinity;
   let h=Math.min(c,d)-2;
   return h===0?0:h===1?Infinity:h===2?1:0;
  }
  let tail=a===1?x.slice(1):x.slice(0,3);
  return Math.min(...tail)>=4?three(tail):Infinity;
 }
 if(m===3)return b===3&&c===3&&Math.max(a,d)>=6?1:Infinity;
 if(m===4&&x.filter(v=>v===4).length>=2)return 1;
 return Infinity;
}
function parts(x){return x.join('').match(/[1-7]+/g)?.map(s=>Array.from(s,Number))||[]}
function bound(x){
 let reserve=0,deficit=0,cost=0;
 for(let c of parts(x)){
  if(c.length===1)reserve+=Math.floor(c[0]/3);
  else if(c.length===2)deficit+=[0,0,1,1,2][Math.min(...c)%5];
  else if(c.length===3)cost+=three(c);
  else if(c.length===4)cost+=four(c);
  else return Infinity;
 }
 let j=Math.max(0,Math.ceil((deficit-reserve)/2));
 return deficit-2*Math.min(j,Math.floor(deficit/2))<=reserve?cost+j:Infinity;
}
function moves(x,n,d){
 const out=[];
 for(let i=0;i+n<=x.length;i++){
  const z=Math.min(...x.slice(i,i+n))-d;
  if(z<0)continue;
  let y=x.slice();y.fill(z,i,i+n);out.push({i,z,y});
 }
 return out;
}
function cuts(y,b){
 for(const [n,d,cost] of [[1,3,0],[2,2,1]]){
  if(cost>b)continue;
  for(const v of moves(y,n,d))if(v.z===0&&bound(v.y)<=b-cost)return true;
 }
 return false;
}
function report(rows){
 let h={},examples=[],sep={},mins={},types={},branch={};
 function inc(o,k){o[k]=(o[k]||0)+1}
 for(const k of rows){
  const [s,b0]=k.split(':'),b=Number(b0),x=Array.from(s,Number),p=parts(x);
  const group=p.length>1?'split':'single';
  const direct=bound(x)<=b;
  inc(h,group+(direct?'Direct':'Pending'));
  if(direct){if(group==='split')inc(sep,p.map(c=>c.length).sort((a,b)=>b-a).join('+'));continue}
  if(group==='single'){
   inc(mins,Math.min(...p[0]));
   for(let v=1;v<=7;v++)if(moves(x,3,1).some(m=>m.z===v-1))inc(types,v);
  }
  const rights=moves(x,3,1).concat(moves(x,2,2));
  const all=rights.every(m=>cuts(m.y,b));
  if(all){inc(h,group+'OneRound');if(group==='single')examples.push(k)}
  if(group==='single')for(const m of moves(x,3,1).filter(m=>m.z===3))inc(branch,cuts(m.y,b)?'closed':'pending');
 }
 return {h,sep,mins,types,branch,examples}
}
const file = path.join(__dirname, 'seven_right_first_upper3_certificate.json');
const rows = Object.keys(JSON.parse(fs.readFileSync(file, 'utf8')).policy);
const tally = report(rows);
let wins = 0;
const keys = new Set();
for (const key of rows) {
  const [s, budget] = key.split(':');
  const x = Array.from(s, Number);
  if (parts(x).length !== 1 || bound(x) <= Number(budget)) continue;
  for (const move of moves(x, 3, 1).filter(move => move.z === 3)) {
    const closed = [0,1,2].some(offset => {
      const y = move.y.slice();
      y[move.i + offset] = 0;
      return bound(y) <= Number(budget);
    });
    if (closed) { wins++; keys.add(key); }
  }
}
console.log({ ...tally, windowVCuts: wins, windowVRows: keys.size });

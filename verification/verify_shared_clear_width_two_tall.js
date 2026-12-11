function verify(){
 const forms=[],ids=new Map();function form(L=[],R=[]){L=[...new Set(L)].sort((a,b)=>a-b);R=[...new Set(R)].sort((a,b)=>a-b);let k=L+"|"+R;if(!ids.has(k)){ids.set(k,forms.length);forms.push([L,R])}return ids.get(k)}
 const zero=form(),one=form([zero]),two=form([one]),lower=[zero],upper=[two];
 for(let k=1;k<=4;k++){lower.push(form([lower[k-1]],[one]));upper.push(form([one],[upper[k-1]]))}
 const lm=new Map();function le(a,b){if(a===b)return true;let k=a+","+b;if(lm.has(k))return lm.get(k);let v=!forms[a][0].some(x=>le(b,x))&&!forms[b][1].some(x=>le(x,a));lm.set(k,v);return v}
 const sign=x=>le(one,x)?le(x,one)?"=":">":le(x,one)?"<":"X";
 const rm=new Map();function end(a,b){if(a>b)return end(b,a);let k=[a,b].join();if(rm.has(k))return rm.get(k);let l=[],r=[];if(a>=3)l.push(end(a-3,b));if(b>=3)l.push(end(a,b-3));if(a>=2){let s=end(a-2,a-2);l.push(s);r.push(s)}let v=form(l,r);rm.set(k,v);return v}
 const pm=new Map();function raw(a,b,h,r){if(a>b)return raw(b,a,h,r);let k=[a,b,h,r].join();if(pm.has(k))return pm.get(k);const A=[a,b].map(x=>Array.from({length:h},(_,i)=>+(i<x)));let L=[],R=[];
 for(let i=0;i<3;i++){let x=i===1?1:0,w=i===2?2:1,d=i===2?2:3,y=Math.max(...A.slice(x,x+w).map(c=>c.lastIndexOf(1)+1));if(y+d>h)continue;let B=A.map(c=>c.slice()),q=r;for(let j=x;j<x+w;j++)for(let p=y;p<y+d;p++)B[j][p]=1;let cleared=false;
 while(q){let masks=B.map(c=>{let m=new Set();for(let p=0;p+4<=h;p++)if(c.slice(p,p+4).every(Boolean))for(let j=p;j<p+4;j++)m.add(j);return m});if(!masks.some(m=>m.size))break;B=B.map((c,i)=>{let n=c.reduce((s,v,j)=>s+(masks[i].has(j)?0:v),0);return Array.from({length:h},(_,j)=>+(j<n))});q--;cleared=true}
 const tops=B.map(c=>c.lastIndexOf(1)+1);let v;if(q===0)v=end(h-tops[0],h-tops[1]);else{if(B.some((c,j)=>c.some((v,p)=>v!==+(p<tops[j]))))throw Error("noncompact");v=raw(...tops,h,q)}L.push(v);if(w===2)R.push(v)}
 let v=form(L,R);pm.set(k,v);return v}
 const expected={14:[">X>X==",">>>>>>"],15:["=XXXXX",">>>XX>",">>>>>X",">>>>>>"],16:[">>X>XX",">>>>>>"],17:["X>>=>>",">>>>>>"],18:[">>>>==",">>>>>>"],19:[">X>X>>",">>>>>>"],20:[">>X>XX",">>>>>>"]};
 const coords=[[0,0],[0,2],[0,3],[2,2],[3,3],[2,3]];
 let tests=0,inequalities=0,rows=[];
 for(let h=14;h<=40;h++){let row=[];for(let r=0;r<=10;r++){let s="";for(const [a,b] of coords){let v=r===0?end(h-a,h-b):raw(a,b,h,r);s+=sign(v);for(let k=1;k<=4;k++){if(!le(lower[k],v)||le(v,lower[k])||!le(v,upper[k])||le(upper[k],v))throw Error("bound "+[h,r,a,b,k]);inequalities+=2}tests++}
 let exp=expected[h]?.[r]||">>>>>>";if(s!==exp)throw Error("sign "+[h,r,s,exp]);row.push(s)}
 let J=sign(end(h-4,h));rows.push({h,J,first:row.slice(0,4)})}
 return {tests,inequalities,rawForms:forms.length,positiveInputs:pm.size,rows:rows.slice(0,9)}
}
console.log(JSON.stringify(verify()));

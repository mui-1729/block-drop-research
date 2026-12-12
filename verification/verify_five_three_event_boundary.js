function verify(){
 const w=5,pack=(n,h)=>Array.from({length:h},(_,i)=>+(i<n)),top=c=>c.lastIndexOf(1)+1,heights=B=>B.map(top),mass=B=>B.flat().reduce((s,x)=>s+x,0);
 function clear(B){let h=B[0].length,D=B.map(c=>c.map(()=>false));for(let i=0;i<w;i++)for(let y=0;y+4<=h;y++)if(B[i].slice(y,y+4).every(Boolean))for(let j=y;j<y+4;j++)D[i][j]=true;for(let i=0;i+4<=w;i++)for(let y=0;y<h;y++)if(B.slice(i,i+4).every(c=>c[y]))for(let j=i;j<i+4;j++)D[j][y]=true;if(!D.some(c=>c.some(Boolean)))return null;return B.map((c,i)=>pack(c.filter((v,y)=>v&&!D[i][y]).length,h))}
 function moves(B,t){let h=B[0].length,a=[];for(let [s,k,d] of t?[["H",3,1],["S",2,2]]:[["V",1,3],["S",2,2]])for(let i=0;i+k<=w;i++){let y=Math.max(...heights(B).slice(i,i+k));if(y+d>h)continue;let C=B.map(c=>c.slice());for(let j=i;j<i+k;j++)for(let p=y;p<y+d;p++)C[j][p]=1;let e=0,c;while(c=clear(C)){C=c;e++}a.push({s,i,y,B:C,e})}return a}
 let boards=0,rightMoves=0,rounds=0,three=0,lowDouble=0,hClear=0,shapes=new Set();
 for(let h=5;h<=9;h++)for(let z=0;z<3**w;z++){let B=Array.from({length:w},(_,i)=>pack(Math.floor(z/3**i)%3,h));if(clear(B))continue;boards++;
 for(let R of moves(B,1)){rightMoves++;if(R.s==="H"&&R.e){if(R.e!==1||heights(R.B).some(x=>x>1))throw Error("H");hClear++}
 if(R.s==="S"){let c=heights(B),a=c[R.i],b=c[R.i+1];let x=Math.max(a,b),two=false;if(x===1&&Math.min(a,b)===0){let mask=c.map((v,i)=>v>=2||i===R.i||i===R.i+1);two=mask.slice(0,4).every(Boolean)||mask.slice(1).every(Boolean)}else if(x===2&&Math.min(a,b)===0){two=R.i===0&&a===2&&c.slice(2).every(Boolean)||R.i===3&&b===2&&c.slice(0,3).every(Boolean)}if((R.e===2)!==two)throw Error("two criterion "+JSON.stringify({B,R}));if(two){lowDouble++;if(heights(R.B).some(x=>x>1)||mass(R.B)>3)throw Error("two exit")}}
 for(let L of moves(R.B,0)){rounds++;let e=R.e+L.e;if(e>3)throw Error("4");if(e===3){three++;if(R.s!=="S"||mass(L.B)>3||heights(L.B).some(x=>x>2)||clear(L.B)||!L.B.every(c=>c.every((v,y)=>v===+(y<top(c)))))throw Error("three");let s=heights(L.B).join(""),r=s.split("").reverse().join("");shapes.add(s<r?s:r)}}}
 }
 return {boards,rightMoves,rounds,three,lowDouble,hClear,threeExitReflectionShapes:[...shapes].sort()}
}
console.log(JSON.stringify(verify(),null,2));

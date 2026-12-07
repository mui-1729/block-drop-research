// 7x7 policy compression: mirror-canonical certificate-guided tie-break.
#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
constexpr int W=7,H=7,N=1<<21,C=1<<14,INF=15;
constexpr U NONE=~U(0);
int power_[W];
vector<uint8_t> cost(N);
vector<array<uint8_t,8>> steps(N);
vector<U> cols,lines,boards(C);
unordered_map<U,int> idx;
int top(U b,int x){U q=b&cols[x];return q?(63-__builtin_clzll(q))/W+1:0;}
int freeId(U b){int id=0;for(int x=0;x<W;x++)id+=(H-top(b,x))*power_[x];return id;}
int need(U b,int t){return (cost[freeId(b)]>>(4*t))&15;}
int dur(U b,int t){return steps[freeId(b)][6+t];}
U rmline(U b){U rm=0;for(U l:lines)if((b&l)==l)rm|=l;return rm;}
U compact(U b){U z=0;for(int x=0;x<W;x++)for(int y=0;y<__builtin_popcountll(b&cols[x]);y++)z|=U(1)<<(W*y+x);return z;}
U mirror(U b){U z=0;for(int y=0;y<H;y++)for(int x=0;x<W;x++)if(b&(U(1)<<(W*y+x)))z|=U(1)<<(W*y+(W-1-x));return z;}
struct Move{array<U,3>s;int k,i;};
vector<Move> moves(U b,int t){
 vector<Move> out;
 for(int k=1;k<=3;k++){
  if((t==0&&k==3)||(t==1&&k==1))continue;
  for(int i=0;i+k<=W;i++){
   int y=0,h=4-k;for(int x=i;x<i+k;x++)y=max(y,top(b,x));
   if(y+h>H)continue;
   U v=b;for(int j=y;j<y+h;j++)v|=((U(1)<<k)-1)<<(W*j+i);
   Move m{{v,NONE,NONE},k,i};
   for(int j=1;j<=2;j++){U r=rmline(v);if(!r)break;v=compact(v&~r);m.s[j]=v;}
   assert(!rmline(v));out.push_back(m);
  }
 }
 return out;
}
pair<U,int> play(const Move&m,int r){int u=0;while(u<2&&u<r&&m.s[u+1]!=NONE)u++;return {m.s[u],r-u};}
struct Opt{int dst,lo,hi,dry;};
int main(){
 for(int i=0;i<W;i++){power_[i]=1<<(3*i);U c=0;for(int y=0;y<H;y++)c|=U(1)<<(W*y+i);cols.push_back(c);}
 for(int y=0;y<H;y++)for(int x=0;x<=W-4;x++)lines.push_back(U(15)<<(W*y+x));
 for(int x=0;x<W;x++)for(int y=0;y<=H-4;y++){U v=0;for(int j=0;j<4;j++)v|=U(1)<<(W*(y+j)+x);lines.push_back(v);}
 // Exact no-clear values: minimum number of Left squares and worst-case plies.
 for(int id=0;id<N;id++){
  int a[W];for(int x=0;x<W;x++)a[x]=(id>>(3*x))&7;
  int l=INF,r=0;array<uint8_t,8> len;
  for(int k=0;k<4;k++){len[2*k]=99;len[2*k+1]=0;}
  for(int k=1;k<=3;k++)for(int i=0;i+k<=W;i++){
   int m=*min_element(a+i,a+i+k)-(4-k);if(m<0)continue;
   int z=id;for(int x=i;x<i+k;x++)z+=(m-a[x])*power_[x];assert(z<id);
   for(int j=0;j<4;j++){
    if(k<3&&j>=(k==2))len[2*j]=min<int>(len[2*j],min(99,1+int(steps[z][2*(j-(k==2))+1])));
    if(k>1)len[2*j+1]=max<int>(len[2*j+1],min(99,1+int(steps[z][2*j])));
   }
   if(k<3)l=min(l,min(INF,int(cost[z]>>4)+(k==2)));
   if(k>1)r=max(r,int(cost[z]&15));
  }
  cost[id]=l|(r<<4);steps[id]=len;
 }
 assert(need(0,0)==2&&need(0,1)==3&&dur(0,0)==11&&dur(0,1)==12);
 vector<char> allowed(C);
 for(int id=0;id<C;id++){
  U b=0;int n=0,nonempty=0;
  for(int x=0;x<W;x++){int h=(id>>(2*x))&3;n+=h;nonempty+=(h>0);for(int y=0;y<h;y++)b|=U(1)<<(W*y+x);}
  boards[id]=b;idx[b]=id;allowed[id]=n<=7&&nonempty<=4&&!rmline(b);
 }
 auto canon=[&](int id){return min(id,idx.at(mirror(boards[id])));};
 constexpr int T=12,STRIDE=2;
 vector<vector<vector<Opt>>> rules(C*5);
 vector<char> good(C*5*STRIDE);
 for(int i=0;i<C;i++)if(allowed[i])for(int r=1;r<=5;r++){
  int id=5*i+r-1;for(int d=0;d<=1;d++)good[id*STRIDE+d]=1;
  for(const Move& rm:moves(boards[i],1)){
   auto [q,k]=play(rm,r);
   if(k==0){if(dur(q,0)>T)rules[id].push_back({});continue;}
   vector<Opt> opts;
   for(const Move& lm:moves(q,0))if(lm.k==1){
    auto [u,v]=play(lm,k);
    if(v==0){if(dur(u,1)<=T)opts.push_back({-1,0,0,0});}
    else if(idx.count(u)&&allowed[idx.at(u)])opts.push_back({idx.at(u),v,r==5?5:v,int(v==r)});
   }
   rules[id].push_back(move(opts));
  }
 }
 auto supports=[&](const Opt&o,int d){
  if(o.dst<0)return true;if(o.dry>d)return false;
  for(int j=o.lo;j<=o.hi;j++)if(!good[(5*o.dst+j-1)*STRIDE+d-o.dry])return false;
  return true;
 };
 for(;;){
  int gone=0;
  for(int id=0;id<C*5;id++)for(int d=0;d<=1;d++)if(good[id*STRIDE+d])
   for(auto&cl:rules[id])if(none_of(cl.begin(),cl.end(),[&](const Opt&o){return supports(o,d);})){good[id*STRIDE+d]=0;gone++;break;}
  if(!gone)break;
 }
 assert(count(allowed.begin(),allowed.end(),1)==1977);
 assert(count(good.begin(),good.end(),1)==14905);
 for(int id=0;id<C;id++)for(int r=1;r<=5;r++)for(int d=0;d<=1;d++)
  assert(good[(5*id+r-1)*STRIDE+d]==good[(5*canon(id)+r-1)*STRIDE+d]);

 set<tuple<int,int,int>> seen;queue<tuple<int,int,int>> todo;
 U openL=(U(1)<<1)|(U(1)<<8)|(U(1)<<15),openR=(U(1)<<5)|(U(1)<<12)|(U(1)<<19);
 for(int r=1;r<=5;r++){
  assert(good[(r-1)*STRIDE+1]);
  assert(good[(5*idx.at(openL)+r-1)*STRIDE+1]);
  assert(good[(5*idx.at(openR)+r-1)*STRIDE+1]);
  seen.insert({0,r,1});todo.push({0,r,1});
  int op=canon(idx.at(openL));seen.insert({op,r,1});todo.push({op,r,1});
 }
 struct Rec{array<int,7> h;int r,d,rs,rw,mask;};
 vector<Rec> records;long long responseCases=0,terminalAfterRight=0;
 while(!todo.empty()){
  auto [id,r,d]=todo.front();todo.pop();U board=boards[id];
  for(const Move& rightMove:moves(board,1)){
   auto [afterRight,remRight]=play(rightMove,r);
   if(remRight==0){++terminalAfterRight;assert(dur(afterRight,0)<=T);continue;}
   ++responseCases;vector<Move> winning;int mask=0;
   for(const Move& leftMove:moves(afterRight,0))if(leftMove.k==1){
    auto [afterLeft,remLeft]=play(leftMove,remRight);bool ok=false;
    if(remLeft==0)ok=dur(afterLeft,1)<=T;
    else if(idx.count(afterLeft)&&allowed[idx.at(afterLeft)]){
     int nextDry=d-int(remLeft==r);
     if(nextDry>=0){
      ok=true;int lo=remLeft,hi=(r==5?5:remLeft);
      for(int rr=lo;rr<=hi;rr++)if(!good[(5*idx.at(afterLeft)+rr-1)*STRIDE+nextDry])ok=false;
     }
    }
    if(ok){winning.push_back(leftMove);mask|=1<<leftMove.i;}
   }
   assert(!winning.empty());
   array<int,7> h{};for(int x=0;x<W;x++)h[x]=top(board,x);
   records.push_back({h,r,d,rightMove.i,rightMove.k,mask});
   // Among certified winning V replies, minimize max height, occupied cells,
   // then maximize clears, then minimize the canonical board ID.
   auto score=[&](const Move&m){
    auto [u,v]=play(m,remRight);int cells=__builtin_popcountll(u),mh=0;
    for(int x=0;x<W;x++)mh=max(mh,top(u,x));
    int clears=remRight-v;
    int code=idx.count(u)?canon(idx.at(u)):min(freeId(u),freeId(mirror(u)));
    return tuple<int,int,int,int>(mh,cells,-clears,code);
   };
   Move chosen=*min_element(winning.begin(),winning.end(),[&](const Move&a,const Move&b){return score(a)<score(b);});
   auto [afterLeft,remLeft]=play(chosen,remRight);if(remLeft==0)continue;
   int nextDry=d-int(remLeft==r),nextId=canon(idx.at(afterLeft));
   int lo=remLeft,hi=(r==5?5:remLeft);
   for(int rr=lo;rr<=hi;rr++){auto st=make_tuple(nextId,rr,nextDry);if(seen.insert(st).second)todo.push(st);}
  }
 }
 set<int> boardShapes;int dry0=0;map<int,int> byBudget;
 for(auto [id,r,d]:seen){boardShapes.insert(id);dry0+=(d==0);byBudget[r]++;}
 assert(dry0==2&&seen.size()==2134&&boardShapes.size()==703);
 assert(responseCases==20389&&terminalAfterRight==3085&&records.size()==20389);
 cout<<"candidate boards="<<count(allowed.begin(),allowed.end(),1)<<"\n";
 cout<<"winning closure classes="<<count(good.begin(),good.end(),1)<<"\n";
 cout<<"reachable canonical state triples="<<seen.size()<<"\n";
 cout<<"reachable canonical board shapes="<<boardShapes.size()<<"\n";
 cout<<"right moves needing a Left response="<<responseCases<<"\n";
 cout<<"right moves ending the clear budget="<<terminalAfterRight<<"\n";
 cout<<"reachable states with no dry allowance="<<dry0<<"\n";
 for(auto [r,n]:byBudget)cout<<"budget class "<<r<<" states="<<n<<"\n";

 map<tuple<int,int,int,int,int,int,int>,Rec> first;bool found=false;
 for(const Rec& z:records){
  int sum=accumulate(z.h.begin(),z.h.end(),0),non=0,mx=0;
  for(int x:z.h){non+=x>0;mx=max(mx,x);}
  auto key=make_tuple(sum,non,mx,z.r,z.d,z.rs,z.rw);auto it=first.find(key);
  if(it==first.end())first.emplace(key,z);
  else if((it->second.mask&z.mask)==0){
   auto printRec=[](const Rec&a){
    cout<<"heights=(";for(int i=0;i<7;i++){if(i)cout<<",";cout<<a.h[i];}
    cout<<"), r="<<a.r<<", dry="<<a.d<<", Right start="<<a.rs<<", width="<<a.rw<<", winning V columns=";
    bool comma=false;for(int j=0;j<7;j++)if(a.mask>>j&1){if(comma)cout<<",";cout<<j;comma=true;}cout<<"\n";
   };
   cout<<"aggregate counterexample (zero-based columns):\n";printRec(it->second);printRec(z);found=true;break;
  }
 }
 assert(found);
}

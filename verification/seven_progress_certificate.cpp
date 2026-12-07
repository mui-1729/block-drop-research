// 7x7 proof certificate: bound dry rounds and endgame length, with <=3 Left squares.
#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
constexpr int W=7, H=7, N=1<<21, C=1<<14, INF=15;
constexpr U NONE=~U(0);
int power[W];
vector<uint8_t> cost(N);
vector<array<uint8_t,8>> steps(N);
int limit=16;
int duration(U b,int t);
vector<U> cols, lines, boards(C);
unordered_map<U,int> indexOf;
int top(U b,int x){U q=b&cols[x];return q?(63-__builtin_clzll(q))/W+1:0;}
int freeId(U b){int id=0;for(int x=0;x<W;x++)id+=(H-top(b,x))*power[x];return id;}
int need(U b,int turn){return (cost[freeId(b)]>>(4*turn))&15;}
int duration(U b,int t){return steps[freeId(b)][6+t];}
U removeMask(U b){U rm=0;for(U l:lines)if((b&l)==l)rm|=l;return rm;}
U compact(U b){U z=0;for(int x=0;x<W;x++)for(int y=0;y<__builtin_popcountll(b&cols[x]);y++)z|=U(1)<<(W*y+x);return z;}
struct Move{array<U,3> s;int width,pos;};
vector<Move> moves(U b,int turn){
 vector<Move> out;
 for(int k=1;k<=3;k++){
  if((turn==0&&k==3)||(turn==1&&k==1))continue;
  for(int i=0;i+k<=W;i++){
   int y=0,h=4-k;for(int x=i;x<i+k;x++)y=max(y,top(b,x));if(y+h>H)continue;
   U v=b;for(int j=y;j<y+h;j++)v|=((U(1)<<k)-1)<<(W*j+i);
   Move m{{v,NONE,NONE},k,i};
   for(int j=1;j<=2;j++){U rm=removeMask(v);if(!rm)break;v=compact(v&~rm);m.s[j]=v;}
   assert(!removeMask(v));out.push_back(m);
  }
 }
 return out;
}
pair<U,int> play(const Move&m,int r){int u=0;while(u<2&&u<r&&m.s[u+1]!=NONE)u++;return {m.s[u],r-u};}
struct Opt{int dst,lo,hi,dry;}; // dst=-1: certified r=0 destination
int main(){
 for(int i=0;i<W;i++){power[i]=1<<(3*i);U c=0;for(int y=0;y<H;y++)c|=U(1)<<(W*y+i);cols.push_back(c);}
 for(int y=0;y<H;y++)for(int x=0;x<=W-4;x++)lines.push_back(U(15)<<(W*y+x));
 for(int x=0;x<W;x++)for(int y=0;y<=H-4;y++){U v=0;for(int j=0;j<4;j++)v|=U(1)<<(W*(y+j)+x);lines.push_back(v);}
 // Exact min-max number of Left squares and plies under a square allowance.
 for(int id=0;id<N;id++){
  int a[W];for(int x=0;x<W;x++)a[x]=(id>>(3*x))&7;
  int l=INF,r=0; array<uint8_t,8> len; for(int k=0;k<4;k++){len[2*k]=99;len[2*k+1]=0;}
  for(int k=1;k<=3;k++)for(int i=0;i+k<=W;i++){
   int m=*min_element(a+i,a+i+k)-(4-k);if(m<0)continue;
   int z=id;for(int x=i;x<i+k;x++)z+=(m-a[x])*power[x];assert(z<id);
   for(int j=0;j<4;j++){
     if(k<3&&j>=(k==2))len[2*j]=min<int>(len[2*j], min(99, 1+int(steps[z][2*(j-(k==2))+1])));
     if(k>1)len[2*j+1]=max<int>(len[2*j+1], min(99, 1+int(steps[z][2*j])));
   }
   if(k<3)l=min(l,min(INF,int(cost[z]>>4)+(k==2)));
   if(k>1)r=max(r,int(cost[z]&15));
  }
  cost[id]=l|(r<<4); steps[id]=len;
 }
 cout<<"no-clear optimum L-first="<<need(0,0)<<" R-first="<<need(0,1)<<"\n";
 assert(need(0,0)==2&&need(0,1)==3);
 cout<<"no-clear plies with <=3 squares: L="<<duration(0,0)<<" R="<<duration(0,1)<<"\n";
 vector<char> allowed(C,0);
 for(int i=0;i<C;i++){
  U b=0;int n=0,nonempty=0;
  for(int x=0;x<W;x++){int h=(i>>(2*x))&3;n+=h;nonempty+=(h>0);for(int y=0;y<h;y++)b|=U(1)<<(W*y+x);}
  boards[i]=b;indexOf[b]=i;allowed[i]=n<=7&&nonempty<=4&&!removeMask(b);
 }
 for(limit=11;limit<=12;limit++){
 vector<vector<vector<Opt>>> rules(C*5);
 vector<char> good(C*5);
 for(int i=0;i<C;i++)if(allowed[i])for(int r=1;r<=5;r++){
  int id=5*i+r-1;good[id]=1;
  for(const auto &rm:moves(boards[i],1)){
   auto [q,k]=play(rm,r);
   if(k==0){if(duration(q,0)>limit)rules[id].push_back({});continue;}
   vector<Opt> opts;
   for(const auto &lm:moves(q,0))if(lm.width==1){
    auto [u,v]=play(lm,k);
    if(!v){if(duration(u,1)<=limit)opts.push_back({-1,0,0,0});}
    else if(indexOf.count(u)&&allowed[indexOf.at(u)])opts.push_back({indexOf.at(u),v,r==5?5:v,int(v==r)});
   }
   rules[id].push_back(move(opts));
  }
 }
 cout<<"candidate boards="<<count(allowed.begin(),allowed.end(),1)<<"\n";
 U second=U(1)<<1|U(1)<<8|U(1)<<15;
 for(int maxdry=0;maxdry<=1;maxdry++){
  int stride=maxdry+1; vector<char> g(C*5*stride);
  for(int id=0;id<C*5;id++)if(good[id])for(int d=0;d<=maxdry;d++)g[id*stride+d]=1;
  auto supports=[&](const Opt&o,int d){if(o.dst<0)return true;if(o.dry>d)return false;for(int j=o.lo;j<=o.hi;j++)if(!g[(5*o.dst+j-1)*stride+d-o.dry])return false;return true;};
  for(;;){int removed=0;for(int id=0;id<C*5;id++)for(int d=0;d<=maxdry;d++)if(g[id*stride+d])for(auto&cl:rules[id])if(none_of(cl.begin(),cl.end(),[&](const Opt&o){return supports(o,d);})){g[id*stride+d]=0;removed++;break;}if(!removed)break;}
  cout<<"tail limit "<<limit<<" dry allowance "<<maxdry<<" count="<<count(g.begin(),g.end(),1)<<"\n";
  for(int r=1;r<=5;r++){
   bool root=g[(r-1)*stride+maxdry], opening=g[(5*indexOf.at(second)+r-1)*stride+maxdry];
   cout<<"r="<<r<<" root="<<root<<" second="<<opening<<"\n";
   if(maxdry==1)assert(root&&opening);
   if(maxdry==0&&limit==12)assert(root==(r>=2)&&opening);
  }
  const int expected[2][2]={{5473,12486},{7426,14905}};
  assert(count(g.begin(),g.end(),1)==expected[limit-11][maxdry]);
  for(int id=0;id<C*5;id++)for(int d=0;d<=maxdry;d++)if(g[id*stride+d])for(auto &cl:rules[id])assert(any_of(cl.begin(),cl.end(),[&](const Opt&o){return supports(o,d);}));
 }
}
}

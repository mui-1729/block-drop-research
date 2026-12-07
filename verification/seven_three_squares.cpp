// 7x7 proof certificate: at most 3 Left squares, all after budget exhaustion.
#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
constexpr int W=7, H=7, N=1<<21, C=1<<14, INF=15;
constexpr U NONE=~U(0);
int power[W];
vector<uint8_t> cost(N);
vector<U> cols, lines, boards(C);
unordered_map<U,int> indexOf;
int top(U b,int x){U q=b&cols[x];return q?(63-__builtin_clzll(q))/W+1:0;}
int freeId(U b){int id=0;for(int x=0;x<W;x++)id+=(H-top(b,x))*power[x];return id;}
int need(U b,int turn){return (cost[freeId(b)]>>(4*turn))&15;}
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
struct Opt{int dst,lo,hi;}; // dst=-1: certified r=0 destination
int main(){
 for(int i=0;i<W;i++){power[i]=1<<(3*i);U c=0;for(int y=0;y<H;y++)c|=U(1)<<(W*y+i);cols.push_back(c);}
 for(int y=0;y<H;y++)for(int x=0;x<=W-4;x++)lines.push_back(U(15)<<(W*y+x));
 for(int x=0;x<W;x++)for(int y=0;y<=H-4;y++){U v=0;for(int j=0;j<4;j++)v|=U(1)<<(W*(y+j)+x);lines.push_back(v);}
 // Exact min-max number of Left squares. INF means Left cannot force a win.
 for(int id=0;id<N;id++){
  int a[W];for(int x=0;x<W;x++)a[x]=(id>>(3*x))&7;
  int l=INF,r=0;
  for(int k=1;k<=3;k++)for(int i=0;i+k<=W;i++){
   int m=*min_element(a+i,a+i+k)-(4-k);if(m<0)continue;
   int z=id;for(int x=i;x<i+k;x++)z+=(m-a[x])*power[x];assert(z<id);
   if(k<3)l=min(l,min(INF,int(cost[z]>>4)+(k==2)));
   if(k>1)r=max(r,int(cost[z]&15));
  }
  cost[id]=l|(r<<4);
 }
 cout<<"no-clear optimum L-first="<<need(0,0)<<" R-first="<<need(0,1)<<"\n";
 assert(need(0,0)==2&&need(0,1)==3);
 vector<char> allowed(C,0);
 for(int i=0;i<C;i++){
  U b=0;int n=0,nonempty=0;
  for(int x=0;x<W;x++){int h=(i>>(2*x))&3;n+=h;nonempty+=(h>0);for(int y=0;y<h;y++)b|=U(1)<<(W*y+x);}
  boards[i]=b;indexOf[b]=i;allowed[i]=n<=7&&nonempty<=4&&!removeMask(b);
 }
 vector<vector<vector<Opt>>> rules(C*5);
 vector<char> good(C*5);
 for(int i=0;i<C;i++)if(allowed[i])for(int r=1;r<=5;r++){
  int id=5*i+r-1;good[id]=1;
  for(const auto &rm:moves(boards[i],1)){
   auto [q,k]=play(rm,r);
   if(k==0){if(need(q,0)>3)rules[id].push_back({});continue;}
   vector<Opt> opts;
   for(const auto &lm:moves(q,0))if(lm.width==1){
    auto [u,v]=play(lm,k);
    if(!v){if(need(u,1)<=3)opts.push_back({-1,0,0});}
    else if(indexOf.count(u)&&allowed[indexOf.at(u)])opts.push_back({indexOf.at(u),v,r==5?5:v});
   }
   rules[id].push_back(move(opts));
  }
 }
 cout<<"candidate boards="<<count(allowed.begin(),allowed.end(),1)<<"\n";
 auto supports=[&](const Opt&o){if(o.dst<0)return true;for(int j=o.lo;j<=o.hi;j++)if(!good[5*o.dst+j-1])return false;return true;};
 for(;;){int removed=0;for(int i=0;i<C*5;i++)if(good[i])for(auto&cl:rules[i])if(none_of(cl.begin(),cl.end(),supports)){good[i]=0;removed++;break;}if(!removed)break;}
 int cnt=count(good.begin(),good.end(),1);cout<<"closed board/budget pairs="<<cnt<<"\n";assert(cnt==7479);
 U second=U(1)<<1|U(1)<<8|U(1)<<15;
 U mirror=U(1)<<5|U(1)<<12|U(1)<<19;
 U center=U(1)<<3|U(1)<<10|U(1)<<17;
 cout<<"second-column opening at r=0 needs "<<need(second,1)<<" squares; center="<<need(center,1)<<" (15=loss)\n";
 assert(need(second,1)==2&&need(mirror,1)==2&&need(center,1)==INF);
 for(int r=1;r<=5;r++){
  int n=0;for(int i=0;i<C;i++)n+=good[5*i+r-1];
  cout<<"budget "<<r<<(r==5?"+":"")<<": "<<n<<" pairs; empty="<<int(good[r-1])<<" second="<<int(good[5*indexOf.at(second)+r-1])<<"\n";
  assert(good[r-1]&&good[5*indexOf.at(second)+r-1]&&good[5*indexOf.at(mirror)+r-1]);
 }
 // Independent final closure check against every stored clause.
 for(int i=0;i<C*5;i++)if(good[i])for(auto &cl:rules[i])assert(any_of(cl.begin(),cl.end(),supports));
}

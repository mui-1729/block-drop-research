// Exact 7x7 partizan certificate. C++17. No game-playing application.
#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
constexpr int N=1<<21,C=1<<14,INF=15;
constexpr U NONE=~U(0);
int p[7],SMASK=63,VMASK=127;
vector<uint8_t> cost(N);
vector<U> cols,lines,boards(C);
unordered_map<U,int> idx;
vector<int> ncell(C),ncol(C);
vector<char> stable(C);
int top(U b,int x){U q=b&cols[x];return q?(63-__builtin_clzll(q))/7+1:0;}
int freeid(U b){int id=0;for(int x=0;x<7;x++)id+=(7-top(b,x))*p[x];return id;}
int need(U b,int t){return (cost[freeid(b)]>>(4*t))&15;}
U rm(U b){U r=0;for(U l:lines)if((b&l)==l)r|=l;return r;}
U pack(U b){U v=0;for(int x=0;x<7;x++)for(int y=0;y<__builtin_popcountll(b&cols[x]);y++)v|=1ull<<(7*y+x);return v;}
struct M{array<U,3>s;int k,i;};
vector<M> moves(U b,int t){
 vector<M> out;
 for(int k=1;k<=3;k++){
  if((t==0&&k==3)||(t==1&&k==1))continue;
  for(int i=0;i+k<=7;i++){
   int y=0,h=4-k;for(int x=i;x<i+k;x++)y=max(y,top(b,x));if(y+h>7)continue;
   U v=b;for(int j=y;j<y+h;j++)v|=((1ull<<k)-1)<<(7*j+i);
   M m{{v,NONE,NONE},k,i};
   for(int j=1;j<=2;j++){U q=rm(v);if(!q)break;v=pack(v&~q);m.s[j]=v;}
   assert(!rm(v));out.push_back(m);
  }
 }return out;
}
pair<U,int> play(M m,int r){int u=0;while(u<2&&u<r&&m.s[u+1]!=NONE)u++;return {m.s[u],r-u};}
struct Opt{int dst,lo,hi;};
vector<vector<vector<Opt>>> rules(C*5);
void init(){
 for(int i=0;i<7;i++){p[i]=1<<(3*i);U c=0;for(int y=0;y<7;y++)c|=1ull<<(7*y+i);cols.push_back(c);}
 for(int y=0;y<7;y++)for(int i=0;i<=3;i++)lines.push_back(15ull<<(7*y+i));
 for(int x=0;x<7;x++)for(int y=0;y<=3;y++){U v=0;for(int j=0;j<4;j++)v|=1ull<<(7*(y+j)+x);lines.push_back(v);}
 for(int id=0;id<N;id++){
  int a[7];for(int x=0;x<7;x++)a[x]=(id>>(3*x))&7;int l=15,r=0;
  for(int k=1;k<=3;k++)for(int i=0;i+k<=7;i++){
   int m=*min_element(a+i,a+i+k)-(4-k);if(m<0)continue;
   int z=id;for(int x=i;x<i+k;x++)z+=(m-a[x])*p[x];assert(z<id);
   if((k==1&&(VMASK>>i&1))||(k==2&&(SMASK>>i&1)))l=min(l,min(15,int(cost[z]>>4)+(k==2)));
   if(k>1)r=max(r,int(cost[z]&15));
  }cost[id]=l|(r<<4);
 }
 for(int i=0;i<C;i++){
  U b=0;for(int x=0;x<7;x++){int h=(i>>(2*x))&3;ncell[i]+=h;ncol[i]+=h>0;for(int y=0;y<h;y++)b|=1ull<<(7*y+x);}
  boards[i]=b;idx[b]=i;stable[i]=!rm(b);
 }
 for(int i=0;i<C;i++)if(stable[i]&&ncell[i]<=7&&ncol[i]<=4)
 for(int r=1;r<=5;r++)for(auto m:moves(boards[i],1)){
  int id=5*i+r-1;auto [q,k]=play(m,r);vector<Opt> cl;
  if(k==0){if(need(q,0)<=3)cl.push_back({-1,0,0});}
  else for(auto lm:moves(q,0))if(lm.k==1){
   auto [u,v]=play(lm,k);
   if(!v){if(need(u,1)<=3)cl.push_back({-1,0,0});}
   else if(idx.count(u)&&stable[idx[u]])cl.push_back({idx[u],v,r==5?5:v});
  }rules[id].push_back(cl);
 }
}
bool supports(const Opt&o,const vector<char>&g){
 if(o.dst<0)return true;
 for(int j=o.lo;j<=o.hi;j++)if(!g[5*o.dst+j-1])return false;
 return true;
}
void prune(vector<char>&g){
 for(;;){int gone=0;
 for(int id=0;id<C*5;id++)if(g[id])for(auto&cl:rules[id]){
  if(none_of(cl.begin(),cl.end(),[&](auto&o){return supports(o,g);})){g[id]=0;gone++;break;}
 }if(!gone)break;}
}
vector<char> close(int cells,int nonempty){
 vector<char>g(C*5);
 for(int i=0;i<C;i++)if(stable[i]&&ncell[i]<=cells&&ncol[i]<=nonempty)for(int r=0;r<5;r++)g[5*i+r]=1;
 prune(g);return g;
}
int mirror(int id){int z=0;for(int x=0;x<7;x++)z=(z<<2)|((id>>(2*x))&3);return z;}
void verify_file(const char* path){
 vector<char>g(C*5);ifstream f(path);assert(f.good());string s,v;int rows=0;
 while(f>>s>>v){
  assert(s.size()==7&&v.size()==5);int a=0;
  for(int j=0;j<7;j++){assert(s[j]>='0'&&s[j]<='3');a|=(s[j]-'0')<<(2*j);}
  int b=mirror(a);assert(stable[a]&&ncell[a]<=7&&ncol[a]<=4);
  for(int r=0;r<5;r++){assert(v[r]=='0'||v[r]=='1');if(v[r]=='1')g[a*5+r]=g[b*5+r]=1;}rows++;
 }
 for(int r=0;r<5;r++)assert(g[r]&&g[60+r]&&g[5*mirror(12)+r]);
 int clauses=0;for(int id=0;id<C*5;id++)if(g[id])for(auto&cl:rules[id]){
  assert(any_of(cl.begin(),cl.end(),[&](auto&o){return supports(o,g);}));clauses++;
 }
 cout<<"shapes="<<rows<<" states="<<count(g.begin(),g.end(),1)<<" clauses="<<clauses<<"\n";
 assert(rows==314&&count(g.begin(),g.end(),1)==1736&&clauses==19096);
}
int main(int argc,char**argv){
 string mode=argc>1?argv[1]:"certificate";
 if(mode=="square"){assert(argc==3);SMASK=stoi(argv[2]);}
 if(mode=="vertical"){assert(argc==3);VMASK=stoi(argv[2]);}
 init();
 if(mode=="certificate"){
  assert(need(0,0)==2&&need(0,1)==3);
  assert(need((1ull<<1)|(1ull<<8)|(1ull<<15),1)==2);
  verify_file(argc>2?argv[2]:"results/seven-314-shapes.txt");
 }else if(mode=="square"||mode=="vertical"){
  auto g=close(7,4);
  cout<<"r0="<<need(0,0)<<","<<need(0,1)<<" second="<<need((1ull<<1)|(1ull<<8)|(1ull<<15),1)
      <<" count="<<count(g.begin(),g.end(),1)<<" roots ";
  for(int r=0;r<5;r++)cout<<int(g[r]);cout<<" opening ";
  for(int r=0;r<5;r++)cout<<int(g[60+r]);cout<<"\n";
 }else return 1;
}

// 7x7: two-round safety rule and direct reset rule.
// C++17, assertions enabled. Finite proof verifier, not a game-playing app.
#include <bits/stdc++.h>
using namespace std;using U=uint64_t;
constexpr int N=1<<21,C=1<<14,INF=15;constexpr U NONE=~U(0);
int p[7];vector<uint8_t> cost(N);vector<U> cols,lines,boards(C);unordered_map<U,int> idx;
int top(U b,int x){U q=b&cols[x];return q?(63-__builtin_clzll(q))/7+1:0;}
int freeid(U b){int id=0;for(int x=0;x<7;x++)id+=(7-top(b,x))*p[x];return id;}
int need(U b,int t){return (cost[freeid(b)]>>(4*t))&15;}
U rm(U b){U r=0;for(U l:lines)if((b&l)==l)r|=l;return r;}
U pack(U b){U v=0;for(int x=0;x<7;x++)for(int y=0;y<__builtin_popcountll(b&cols[x]);y++)v|=1ull<<(7*y+x);return v;}
struct M{array<U,3>s;int k,i;};
vector<M> moves(U b,int t){vector<M> out;for(int k=1;k<=3;k++){if((t==0&&k==3)||(t==1&&k==1))continue;for(int i=0;i+k<=7;i++){int y=0,h=4-k;for(int x=i;x<i+k;x++)y=max(y,top(b,x));if(y+h>7)continue;U v=b;for(int j=y;j<y+h;j++)v|=((1ull<<k)-1)<<(7*j+i);M m{{v,NONE,NONE},k,i};for(int j=1;j<=2;j++){U q=rm(v);if(!q)break;v=pack(v&~q);m.s[j]=v;}assert(!rm(v));out.push_back(m);}}return out;}
pair<U,int> play(M m,int r){int u=0;while(u<2&&u<r&&m.s[u+1]!=NONE)u++;return {m.s[u],r-u};}
struct Opt{int dst,lo,hi;};
vector<vector<vector<Opt>>> rules(C*5);
vector<int> nc(C),nz(C),lf(C),rf(C);vector<char> stable(C);
void init(){for(int i=0;i<7;i++){p[i]=1<<(3*i);U c=0;for(int y=0;y<7;y++)c|=1ull<<(7*y+i);cols.push_back(c);}for(int y=0;y<7;y++)for(int i=0;i<=3;i++)lines.push_back(15ull<<(7*y+i));for(int x=0;x<7;x++)for(int y=0;y<=3;y++){U v=0;for(int j=0;j<4;j++)v|=1ull<<(7*(y+j)+x);lines.push_back(v);}
 for(int id=0;id<N;id++){int a[7];for(int x=0;x<7;x++)a[x]=(id>>(3*x))&7;int l=15,r=0;for(int k=1;k<=3;k++)for(int i=0;i+k<=7;i++){int m=*min_element(a+i,a+i+k)-(4-k);if(m<0)continue;int z=id;for(int x=i;x<i+k;x++)z+=(m-a[x])*p[x];if(k<3)l=min(l,min(15,int(cost[z]>>4)+(k==2)));if(k>1)r=max(r,int(cost[z]&15));}cost[id]=l|(r<<4);}
 for(int i=0;i<C;i++){U b=0;for(int x=0;x<7;x++){int h=(i>>(2*x))&3;nc[i]+=h;nz[i]+=h>0;for(int y=0;y<h;y++)b|=1ull<<(7*y+x);}boards[i]=b;idx[b]=i;stable[i]=!rm(b);lf[i]=need(b,0);rf[i]=need(b,1);}
 for(int i=0;i<C;i++)if(stable[i])for(int r=1;r<=5;r++)for(auto m:moves(boards[i],1)){int id=5*i+r-1;auto [q,k]=play(m,r);vector<Opt>cl;if(k==0){if(need(q,0)<=3)cl.push_back({-1,0,0});}else for(auto lm:moves(q,0))if(lm.k==1){auto[u,v]=play(lm,k);if(!v){if(need(u,1)<=3)cl.push_back({-1,0,0});}else if(idx.count(u)&&stable[idx[u]])cl.push_back({idx[u],v,r==5?5:v});}rules[id].push_back(cl);}}
bool supports(const Opt&o,const vector<char>&g){if(o.dst<0)return true;for(int j=o.lo;j<=o.hi;j++)if(!g[5*o.dst+j-1])return false;return true;}
bool roots(const vector<char>&g){for(int r=0;r<5;r++)if(!g[r]||!g[60+r])return false;return true;}
int main(){init();vector<char> f(C*5);for(int i=0;i<C;i++)if(stable[i])for(int r=0;r<5;r++)f[5*i+r]=1;assert(need(0,0)==2&&need(0,1)==3&&need(boards[12],1)==2);int expected[]={36560,34908,34814,34814};int classExpected[4][5]={{7312,7312,7312,7312,7312},{6069,6907,7308,7312,7312},{6067,6843,7280,7312,7312},{6067,6843,7280,7312,7312}};for(int k=0;k<=3;k++){int total=count(f.begin(),f.end(),1);assert(total==expected[k]&&roots(f));cout<<"depth "<<k<<" n="<<total<<" class=";for(int r=0;r<5;r++){int n=0;for(int i=0;i<C;i++)n+=f[5*i+r];assert(n==classExpected[k][r]);cout<<n<<",";}cout<<endl;if(k==3)break;vector<char> next=f;for(int id=0;id<C*5;id++)if(f[id])for(auto&cl:rules[id])if(none_of(cl.begin(),cl.end(),[&](auto&o){return supports(o,f);})){next[id]=0;break;}if(k==2)assert(next==f);f.swap(next);}
long long cases=0;int minUsed=4,maxUsed=0;for(int i=0;i<C;i++)if(stable[i])for(auto m:moves(boards[i],1)){auto[q,k]=play(m,7);int x=0;if(k<7){while(x<7&&!top(q,x))x++;if(x==7)x=0;}else{x=m.i;for(int j=m.i+1;j<m.i+m.k;j++)if(top(boards[i],j)>top(boards[i],x))x=j;}bool ok=false;for(auto lm:moves(q,0))if(lm.k==1&&lm.i==x){auto[u,v]=play(lm,k);assert(idx.count(u)&&stable[idx[u]]&&v>=4&&v<7);minUsed=min(minUsed,7-v);maxUsed=max(maxUsed,7-v);ok=true;break;}assert(ok);cases++;}cout<<"reset rule cases="<<cases<<" clears="<<minUsed<<".."<<maxUsed<<endl;
}

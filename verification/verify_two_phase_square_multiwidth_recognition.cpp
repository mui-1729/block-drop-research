// g++ -O3 -std=c++17 verify_two_phase_square_multiwidth_recognition.cpp -o verify
// ./verify 4; ./verify 5
#include <bits/stdc++.h>
using namespace std;using U=uint32_t;using ID=int;
constexpr int K=4,M=64,DEN=65536,INF=1<<29;
int n,mask,top[32],pc[32],pw[5],nc;int half[6]={DEN/4,DEN/4,DEN/2,DEN/2,DEN,DEN};
struct Cut{int a,b;bool ai,bi;};using Prof=array<Cut,M*K>;
vector<Prof> prof;
int fd(int a,int b){int q=a/b;return a<0&&a%b?q-1:q;}int cd(int a,int b){return -fd(-a,b);}
Cut cut(int a,bool ai,int b,bool bi){
 if(a>b||(a==b&&!(ai&&bi)))return{a,b,ai,bi};if(a==b)return{a,a,true,true};
 for(int d=DEN;d;d/=2){int lo=a==-INF?-INF:ai?cd(a,d):fd(a,d)+1;int hi=b==INF?INF:bi?fd(b,d):cd(b,d)-1;if(lo<=hi){int x=max(lo,min(0,hi))*d;return{x,x,true,true};}}abort();
}
void left(int &a,bool &ai,Cut c){if(c.b>a){a=c.b;ai=!c.bi;}else if(c.b==a)ai&=!c.bi;}
void right(int &b,bool &bi,Cut c){if(c.a<b){b=c.a;bi=!c.ai;}else if(c.a==b)bi&=!c.ai;}
Cut shift(Cut c,int x){c.a+=x;c.b+=x;return c;}
map<pair<vector<ID>,vector<ID>>,ID> cache;
ID calc(vector<ID>L,vector<ID>R){
 for(auto v:{&L,&R}){sort(v->begin(),v->end());v->erase(unique(v->begin(),v->end()),v->end());}
 auto key=make_pair(L,R);if(cache.count(key))return cache[key];Prof z;
 for(int p=0;p<M;p++){int a0=-INF,b0=INF;bool ai0=true,bi0=true;
  for(int k=0;k<K;k++){int a=a0,b=b0;bool ai=ai0,bi=bi0;
   for(ID x:L)left(a,ai,prof[x][p*K+k]);for(ID x:R)right(b,bi,prof[x][p*K+k]);
   for(int i=0;i<6;i++)if(p>>i&1){int j=p^(1<<i);left(a,ai,shift(z[j*K+k],half[i]));right(b,bi,shift(z[j*K+(k^(i%2))],-half[i]));}
   z[p*K+k]=cut(a,ai,b,bi);left(a0,ai0,z[p*K+k]);right(b0,bi0,z[p*K+k]);
  }}ID x=prof.size();prof.push_back(z);return cache[key]=x;
}
U del(U b){U d=0;for(int i=0;i<n;i++){int x=(b>>(n*i))&mask;int a=x&(x>>1)&(x>>2)&(x>>3);d|=(a|(a<<1)|(a<<2)|(a<<3))<<(n*i);}U z=b&(b>>n)&(b>>(2*n))&(b>>(3*n));for(int i=0;i<n-3;i++){U a=(z>>(n*i))&mask;for(int j=i;j<i+4;j++)d|=a<<(n*j);}return d;}
U compact(U b){U a=0;for(int i=0;i<n;i++)a|=((1u<<pc[(b>>(n*i))&mask])-1)<<(n*i);return a;}
int code(U b){int c=0;for(int i=0;i<n;i++)c+=pw[i]*top[(b>>(n*i))&mask];return c;}
U fromcode(int c){U b=0;for(int i=0;i<n;i++){b|=((1u<<(c%(n+1)))-1)<<(n*i);c/=n+1;}return b;}
struct Move{U bits;int p,newc;};vector<Move> ml[7776];
void init(){mask=(1<<n)-1;nc=1;for(int i=0;i<n;i++){pw[i]=nc;nc*=n+1;}for(int i=0;i<=mask;i++){top[i]=i?32-__builtin_clz(i):0;pc[i]=__builtin_popcount(i);}for(int c=0;c<nc;c++){U b=fromcode(c);int t[5];for(int i=0;i<n;i++)t[i]=top[(b>>(n*i))&mask];for(int w=1;w<=3;w++)for(int i=0;i+w<=n;i++){int a=*max_element(t+i,t+i+w),d=4-w;if(a+d>n)continue;U m=0;int c2=c;for(int j=i;j<i+w;j++){m|=((1<<d)-1)<<(a+n*j);c2+=(a+d-t[j])*pw[j];}ml[c].push_back({m,w==1?1:w==2?3:2,c2});}}}
ID zero[7776];bool done[7776];
ID zv(int c){if(done[c])return zero[c];vector<ID>L,R;for(auto m:ml[c]){ID v=zv(m.newc);if(m.p&1)L.push_back(v);if(m.p&2)R.push_back(v);}done[c]=1;return zero[c]=calc(L,R);}
map<pair<U,int>,ID> memo;
ID eval(U b,int r){if(!r)return zv(code(b));auto key=make_pair(b,r);if(memo.count(key))return memo[key];vector<ID>L,R;for(auto m:ml[code(b)]){U e=b|m.bits;int j=r;while(j){U d=del(e);if(!d)break;e=compact(e&~d);j--;}ID v=eval(e,j);if(m.p&1)L.push_back(v);if(m.p&2)R.push_back(v);}return memo[key]=calc(L,R);}
using Exact=tuple<int,int,int>;
optional<Exact> exact(ID z){optional<Exact> e;for(int p=0;p<M;p++)for(int k=0;k<K;k++){auto c=prof[z][p*K+k];if(c.a==c.b&&c.ai&&c.bi){assert(!e);int t=0;for(int i=1;i<6;i+=2)if(p>>i&1)t^=1;e=Exact(c.a,p,k^t);}}return e;}
bool leq(Cut c,int x){return x>c.a||(x==c.a&&c.ai);}
bool geq(Cut c,int x){return x<c.b||(x==c.b&&c.bi);}
void scan(vector<U>const& boards,int r){
 map<Exact,int> ct,dom;map<Exact,U> example,domex;int found=0,old=0;
 for(U b:boards)if(auto x=exact(eval(b,r))){found++;ct[*x]++;example[*x]=b;auto [q,p,k]=*x;if(p==0||p==4)old++;
  if(p&&!(p&(p-1))){int i=__builtin_ctz((unsigned)p),a=q+half[i],c=q-half[i],l=0,rr=0;bool good=true;
   for(auto m:ml[code(b)]){U e=b|m.bits;int j=r;while(j){U d=del(e);if(!d)break;e=compact(e&~d);j--;}ID v=eval(e,j);
    if(m.p&1){Cut z=prof[v][k];good&=leq(z,a);if(leq(z,a)&&geq(z,a))l++;}
    if(m.p&2){Cut z=prof[v][k^(i%2)];good&=geq(z,c);if(leq(z,c)&&geq(z,c))rr++;}}
   if(good&&l&&rr){dom[*x]++;domex[*x]=b;}
  }}
 cout<<"n="<<n<<" r="<<r<<" boards="<<boards.size()<<" found="<<found<<" old="<<old<<" exact_types="<<ct.size()<<" cache="<<cache.size()<<endl;
 const int f4[]={508,294,232,228},o4[]={397,284,216,228},t4[]={19,13,15,9};
 const int f5[]={4206,2239,1467,1220},o5[]={3069,2145,1424,1212},t5[]={33,27,21,11};
 assert(found==(n==4?f4[r]:f5[r])&&old==(n==4?o4[r]:o5[r])&&ct.size()==(size_t)(n==4?t4[r]:t5[r]));
 for(auto [e,c]:ct){auto [q,p,k]=e;if(p==0||p==4)continue;U b=example[e];cout<<" NEW "<<q<<" "<<p<<" "<<k<<" count "<<c<<" example";for(int i=0;i<n;i++)cout<<" "<<((b>>(n*i))&mask);cout<<" direct_dom "<<dom[e];if(dom[e]){cout<<" dom_example";for(int i=0;i<n;i++)cout<<" "<<((domex[e]>>(n*i))&mask);}cout<<endl;}
}
int main(int argc,char**argv){assert(argc==2);n=atoi(argv[1]);assert(n==4||n==5);init();vector<U>Z,D;set<U>seen;for(int c=0;c<nc;c++){U b=fromcode(c);Z.push_back(b);if(!del(b))seen.insert(b),D.push_back(b);}for(size_t i=0;i<D.size();i++)for(auto m:ml[code(D[i])]){U e=D[i]|m.bits;if(!del(e)&&seen.insert(e).second)D.push_back(e);}assert(D.size()==(n==4?455:3993));scan(Z,0);for(int r=1;r<=3;r++)scan(D,r);}

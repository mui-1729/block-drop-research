// g++ -O3 -std=c++17 verify_two_phase_square_numeric_alphabet.cpp -o verify
// ./verify 4
// ./verify 5  (dense comparison memo: about 1.99 GB)
#define main nondicot_main
#include "verify_two_phase_square_nondicot.cpp"
#undef main
U raw(vector<U> a,vector<U>b){U id=nodes.size();nodes.emplace_back();nodes[id].c[0]=move(a);nodes[id].c[1]=move(b);return id;}
U pos,neg,hot;
unordered_map<int,U> pids;
U proxy(int b){b=canon(b);if(pids.count(b))return pids[b];U id=raw({},{});pids[b]=id;int mask=(1<<n)-1;
 for(int p=0;p<2;p++){vector<U> ch;for(int w=1+p;w<=2+p;w++)for(int i=0;i+w<=n;i++){int h=4-w,t=0;for(int j=i;j<i+w;j++)t=max(t,top((b>>(n*j))&mask));if(t+h>n)continue;int e=b;for(int j=i;j<i+w;j++)e|=((1<<h)-1)<<(t+n*j);int c=clearb(e);if(c<0){ch.push_back(proxy(e));continue;}while(true){int d=clearb(c);if(d<0)break;c=d;}bool good=false,two=false;for(int j=0;j<n;j++){int v=top((c>>(n*j))&mask);if(v==3)good=true;if(v==2)two=true;}good|=!two;ch.push_back(n==5?pos:good?neg:hot);}sort(ch.begin(),ch.end());ch.erase(unique(ch.begin(),ch.end()),ch.end());nodes[id].c[p]=move(ch);}return id;
}
using Q=pair<long long,int>;
map<U,optional<Q>> numeric_cache;
long long fdiv(long long a,long long b){long long q=a/b;if(a<0&&a%b)q--;return q;}
optional<Q> numeric(U a){
 if(numeric_cache.count(a))return numeric_cache[a];auto L=nodes[a].c[0],R=nodes[a].c[1];optional<Q> res;
 if(L.empty()&&R.empty())res=Q{0,0};
 else if(L.size()<=1&&R.size()<=1){
  optional<Q> l,r;if(!L.empty())l=numeric(L[0]);if(!R.empty())r=numeric(R[0]);
  if((L.empty()||l)&&(R.empty()||r)){
   if(!l){auto [x,p]=*r;assert(p<40);res=Q{min(0LL,fdiv(x-1,1LL<<p)),0};}
   else if(!r){auto [x,p]=*l;assert(p<40);res=Q{max(0LL,fdiv(x,1LL<<p)+1),0};}
   else{
    int d=max(l->second,r->second);assert(d<40);
    long long A=l->first*(1LL<<(d-l->second)),B=r->first*(1LL<<(d-r->second));
    if(A<B)for(int p=0;p<=d+1;p++){long long x,y;if(p<=d){long long div=1LL<<(d-p);x=fdiv(A,div)+1;y=fdiv(B-1,div);}else{x=2*A+1;y=2*B-1;}if(x<=y){long long z=max(x,min(0LL,y));res=Q{z,p};break;}}
   }
  }
 }
 return numeric_cache[a]=res;
}
string qs(Q q){return to_string(q.first)+(q.second?"/"+to_string(1LL<<q.second):"");}

// Numeric germs of a raw short game with an external integer and +/-epsilon.
vector<uint8_t> gm;
bool germ(U u,int p,int k,int sign){
 size_t idx=(((size_t)u*2+p)*3+(k+1))*3+(sign+1);if(gm[idx])return gm[idx]==2;
 bool goal=p==0,ans=!goal;
 for(U v:nodes[u].c[p])if(germ(v,1-p,k,sign)==goal){ans=goal;goto done;}
 if(((p==0&&k>0)||(p==1&&k<0))&&germ(u,1-p,k+(p?1:-1),sign)==goal){ans=goal;goto done;}
 if(sign&&germ(u,1-p,k,((p==0)==(sign==1))?0:sign)==goal){ans=goal;goto done;}
 done:gm[idx]=1+ans;return ans;
}
void audit_all(size_t orig){set<U> checked;for(U u=0;u<orig;u++){U c=canonical(u);assert(le(u,c)&&le(c,u));checked.insert(c);}for(U x:checked)for(int p=0;p<2;p++)for(U y:nodes[x].c[p]){for(U z:nodes[x].c[p])if(z!=y)assert(!(p?le(z,y):le(y,z)));for(U z:nodes[y].c[1-p])assert(!(p?le(x,z):le(z,x)));}cout<<"equal raw/canonical "<<orig<<"; irreducible canonical roots "<<checked.size()<<"\n";}
int main(int argc,char**argv){n=atoi(argv[1]);int cutoff=n==4?17:8;int mask=(1<<n)-1;vector<int> S;for(int t=0;t<(1<<(2*n));t++){int b=0;for(int i=0;i<n;i++)b|=((1<<((t>>(2*i))&3))-1)<<(n*i);if(canon(b)==b&&clearb(b)<0)S.push_back(b);}int cap=1;for(int i=0;i<n;i++)cap*=n+1;for(int t=0;t<cap;t++){int x=t,b=0;for(int i=0;i<n;i++){b|=((1<<(x%(n+1)))-1)<<(n*i);x/=n+1;}get(b,0);}for(int r=1;r<cutoff;r++)for(int b:S)get(b,r);size_t low=nodes.size();for(int b:S)get(b,cutoff);U z=raw({},{}),star=raw({z},{z}),mone=raw({},{z});pos=raw({z},{star});neg=raw({star},{z});hot=raw({neg},{mone});for(int b:S)proxy(b);size_t orig=nodes.size();gm.resize(orig*18);int germ_count=0;
 for(int r=cutoff-2;r<=cutoff;r++)for(int b:S){int a=n==5?0:1;bool good=false,two=false;for(int j=0;j<n;j++){int v=top((b>>(n*j))&mask);if(v==3)good=true;if(v==2)two=true;}good|=!two;U expected=n==5?pos:good?neg:hot;U actual=get(b,r);
 for(int p=0;p<2;p++)for(int k=a-1;k<=a;k++)for(int sign=-1;sign<=1;sign++){assert(germ(actual,p,k,sign)==germ(expected,p,k,sign));germ_count++;}}
 cout<<"three-layer numeric germ coordinates "<<germ_count<<endl;N=orig*2+100;cerr<<"n="<<n<<" low="<<low<<" proxy D="<<pids.size()<<" all="<<orig<<" matrix "<<N*N<<endl;memo.resize(N*N);cf.resize(orig,UINT32_MAX);audit_all(orig);map<Q,int> lows,highs;map<Q,int> example;int lowtotal=0,hightotal=0;for(U u=0;u<low;u++){U c=canonical(u);auto q=numeric(c);if(q){lows[*q]++;lowtotal++;assert(le(u,c)&&le(c,u));}}for(auto [b,u]:pids){U c=canonical(u);auto q=numeric(c);if(q){highs[*q]++;hightotal++;example[*q]=b;assert(le(u,c)&&le(c,u));}}set<Q> lowset,highset;for(auto [q,v]:lows)lowset.insert(q);for(auto [q,v]:highs)highset.insert(q);
 if(n==4){assert(low==4021&&pids.size()==231&&lowtotal==1585&&hightotal==80);assert((lowset==set<Q>{{-2,0},{-1,0},{-1,1},{-3,3},{-1,2},{-1,3},{0,0},{1,2},{1,1},{3,2},{1,0},{2,0}}));assert((highset==set<Q>{{-1,0},{0,0}}));}
 else{assert(low==18199&&pids.size()==2029&&lowtotal==4657&&hightotal==400);assert((lowset==set<Q>{{-1,0},{-1,1},{-3,3},{-1,2},{-1,3},{-1,4},{0,0},{1,2},{1,1},{3,2},{1,0},{2,0},{3,0}}));assert((highset==set<Q>{{-1,0},{-1,1},{0,0},{1,0}}));}
 cout<<"low numeric "<<lowtotal<<" alphabet: ";for(auto [q,v]:lows)cout<<qs(q)<<":"<<v<<" ";cout<<endl;cout<<"high numeric "<<hightotal<<" alphabet: ";for(auto [q,v]:highs)cout<<qs(q)<<":"<<v<<" ";cout<<endl;for(auto [q,b]:example){cout<<"proxy example "<<qs(q)<<" masks";for(int i=0;i<n;i++)cout<<" "<<((b>>(n*i))&mask);cout<<endl;}}

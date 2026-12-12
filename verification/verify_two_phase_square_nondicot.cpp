// Reproduce canonical-form obstruction and irreducibility audit.
// g++ -O3 -std=c++17 verify_two_phase_square_nondicot.cpp -o verify
// ./verify 4 15
// ./verify 5 6
#include <bits/stdc++.h>
using namespace std;using U=uint32_t; using L=uint64_t;

int n=4;
int rev(int b){int out=0;for(int i=0;i<n;i++)out=(out<<n)|((b>>(n*i))&((1<<n)-1));return out;}
int canon(int b){return min(b,rev(b));}
int top(int v){return v?32-__builtin_clz((unsigned)v):0;}
int clearb(int b){
 int d=0, mask=(1<<n)-1;
 for(int i=0;i<n;i++){int v=(b>>(n*i))&mask;int a=v&(v>>1)&(v>>2)&(v>>3);d|=(a|(a<<1)|(a<<2)|(a<<3))<<(n*i);}
 for(int i=0;i+3<n;i++){int a=((b>>(n*i))&(b>>(n*(i+1)))&(b>>(n*(i+2)))&(b>>(n*(i+3))))&mask;for(int j=i;j<i+4;j++)d|=a<<(n*j);}
 if(!d)return -1;int c=0;for(int i=0;i<n;i++)c|=((1<<__builtin_popcount(((b&~d)>>(n*i))&mask))-1)<<(n*i);return c;
}
struct Node{vector<U> c[2];};vector<Node> nodes;unordered_map<uint64_t,U> ids;
U get(int b,int r){
 int mask=(1<<n)-1;
 if(!r){int c=0;for(int i=0;i<n;i++)c|=((1<<top((b>>(n*i))&mask))-1)<<(n*i);b=c;}
 b=canon(b);uint64_t key=b+((uint64_t)r<<(n*n));auto it=ids.find(key);if(it!=ids.end())return it->second;U id=nodes.size();ids[key]=id;nodes.emplace_back();
 for(int p=0;p<2;p++){vector<U> ch;for(int w=1+p;w<=2+p;w++)for(int i=0;i+w<=n;i++){int h=4-w,t=0;for(int j=i;j<i+w;j++)t=max(t,top((b>>(n*j))&mask));if(t+h>n)continue;int e=b;for(int j=i;j<i+w;j++)e|=((1<<h)-1)<<(t+n*j);int rr=r;while(rr){int c=clearb(e);if(c<0)break;e=c;rr--;}ch.push_back(get(e,rr));}sort(ch.begin(),ch.end());ch.erase(unique(ch.begin(),ch.end()),ch.end());nodes[id].c[p]=move(ch);}return id;
}
vector<uint8_t> memo;size_t N;size_t calls=0;
bool le(U a,U b){if(a==b)return true;size_t key=(size_t)a*N+b;auto m=memo[key];if(m)return m==2;calls++;for(U c:nodes[a].c[0])if(le(b,c)){memo[key]=1;return false;}for(U c:nodes[b].c[1])if(le(c,a)){memo[key]=1;return false;}memo[key]=2;return true;}

map<pair<vector<U>,vector<U>>,U> intern;vector<U> cf;
U mk(vector<U>a,vector<U>b){auto k=make_pair(a,b);auto it=intern.find(k);if(it!=intern.end())return it->second;U id=nodes.size();assert(id<N);nodes.emplace_back();nodes[id].c[0]=move(a);nodes[id].c[1]=move(b);intern[k]=id;return id;}
void prune(vector<U>&a,int p){sort(a.begin(),a.end());a.erase(unique(a.begin(),a.end()),a.end());for(size_t i=0;i<a.size();){bool bad=false;for(size_t j=0;j<a.size();j++)if(i!=j&&(p?le(a[j],a[i]):le(a[i],a[j]))){bad=true;break;}if(bad)a.erase(a.begin()+i);else i++;}}
U reduce(U orig,vector<U> a,vector<U> b){vector<U> c[2]={move(a),move(b)};for(int p=0;p<2;p++){while(true){prune(c[p],p);bool changed=false;for(size_t i=0;i<c[p].size()&&!changed;i++)for(U j:nodes[c[p][i]].c[1-p])if(p?le(orig,j):le(j,orig)){c[p].erase(c[p].begin()+i);for(U k:nodes[j].c[p])c[p].push_back(k);changed=true;break;}if(!changed)break;}}return mk(c[0],c[1]);}
U canonical(U a){if(cf[a]!=UINT32_MAX)return cf[a];vector<U> c[2];for(int p=0;p<2;p++)for(U b:nodes[a].c[p])c[p].push_back(canonical(b));return cf[a]=reduce(a,move(c[0]),move(c[1]));}
map<U,int> bd;int birth(U a){if(bd.count(a))return bd[a];int b=0;for(int p=0;p<2;p++)for(U c:nodes[a].c[p])b=max(b,birth(c)+1);return bd[a]=b;}
void visit(U a,set<U>&out){if(!out.insert(a).second)return;for(int p=0;p<2;p++)for(U c:nodes[a].c[p])visit(c,out);}

void witness(U a){
 deque<pair<U,vector<pair<int,U>>>> q;set<U>seen;q.push_back({a,{}});
 while(!q.empty()){auto [v,path]=q.front();q.pop_front();if(!seen.insert(v).second)continue;
 if(nodes[v].c[0].empty()!=nodes[v].c[1].empty()){
 cout<<"one-sided witness: root "<<a<<" path ";for(auto [p,w]:path)cout<<(p?'R':'L')<<":"<<w<<" ";cout<<" end birthday "<<birth(v)<<" L/R sizes "<<nodes[v].c[0].size()<<"/"<<nodes[v].c[1].size()<<endl;return;}
 for(int p=0;p<2;p++)for(U w:nodes[v].c[p]){auto cp=path;cp.push_back({p,w});q.push_back({w,cp});}
 }cout<<"dicot "<<a<<endl;
}
void audit(U a){set<U> all;visit(a,all);for(U x:all){for(int p=0;p<2;p++){for(U y:nodes[x].c[p]){for(U z:nodes[x].c[p])if(z!=y)assert(!(p?le(z,y):le(y,z)));for(U z:nodes[y].c[1-p])assert(!(p?le(x,z):le(z,x)));}}}cout<<"irreducibility nodes "<<all.size()<<endl;}
int main(int argc,char**argv){n=atoi(argv[1]);int r=atoi(argv[2]);vector<U> roots;if(n==4)roots={get(1<<(3*n),r),get(1<<(2*n),r),get(0,r)};else roots={get(0,r)};size_t orig=nodes.size();N=orig*2+100;cerr<<"orig="<<orig<<" matrix "<<N*N<<endl;memo.resize(N*N);cf.resize(orig,UINT32_MAX);for(U g:roots){U c=canonical(g);assert(le(g,c)&&le(c,g));cout<<"root "<<g<<" canonical "<<c<<" bday "<<birth(c)<<endl;audit(c);witness(c);} }

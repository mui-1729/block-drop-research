// g++ -O3 -std=c++17 verify_two_phase_lifted_packing_rank.cpp -o /tmp/rank_full && /tmp/rank_full
#include <bits/stdc++.h>
using namespace std;
int n,mask;
struct M{int i,w,h;};vector<M> m[2];
int roof(int x){return x?32-__builtin_clz((unsigned)x):0;}
bool clear(int x){int a[5];for(int i=0;i<n;i++){a[i]=(x>>(n*i))&mask;if(a[i]&(a[i]>>1)&(a[i]>>2)&(a[i]>>3))return true;}for(int i=0;i+3<n;i++)if(a[i]&a[i+1]&a[i+2]&a[i+3])return true;return false;}
int land(int x,M a){int b=0;for(int i=a.i;i<a.i+a.w;i++)b=max(b,roof((x>>(n*i))&mask));return b;}
int block(M a,int b){int v=((1<<a.h)-1)<<b,x=0;for(int i=a.i;i<a.i+a.w;i++)x|=v<<(n*i);return x;}
int move(int x,M a){int b=land(x,a);return b+a.h>n?-1:x|block(a,b);}
vector<int8_t> mem[2];
int rightcount(int x,int t){auto &z=mem[t][x];if(z>=0)return z;int d=0;for(auto a:m[t]){int y=move(x,a);if(y>=0&&!clear(y))d=max(d,(t==1)+rightcount(y,1-t));}return z=d;}
vector<int> lifted(int x,int t){vector<int> out;for(auto a:m[t])for(int b=land(x,a);b+a.h<=n;b++){int v=block(a,b);if(!clear(x|v))out.push_back(v);}return out;}
int packing_rank(int x){int C=n*(n==4?3:4)-__builtin_popcount((unsigned)x),cap=(C+3)/6;if(cap==0)return 0;auto R=lifted(x,1);if(R.empty())return 0;if(cap==1)return 1;auto L=lifted(x,0);for(int i=0;i<(int)R.size();i++)for(int j=i+1;j<(int)R.size();j++){if((R[i]&R[j])||clear(x|R[i]|R[j]))continue;int p=R[i]|R[j];for(int l:L)if(!(p&l)&&!clear(x|p|l))return cap;}return 1;}
bool mutual_exclusion(int x){for(auto a:m[1]){int y=move(x,a);if(y<0)continue;for(auto b:m[1])if(move(y,b)>=0)return false;}return true;}
int main(){for(n=4;n<=5;n++){mask=(1<<n)-1;for(int t=0;t<2;t++){m[t].clear();for(int w=(t?2:1);w<=(t?3:2);w++)for(int i=0;i+w<=n;i++)m[t].push_back({i,w,4-w});mem[t].assign(1<<(n*n),-1);}long long table[4][4]={},all=0,mu=0,new0=0,q[4][21]={},maxroof[4][6]={};for(int x=0;x<(1<<(n*n));x++){if(clear(x))continue;all++;int j=packing_rank(x),k=max(rightcount(x,0),rightcount(x,1));assert(k<=j);table[j][k]++;bool mm=mutual_exclusion(x);mu+=mm;new0+=(!mm&&j<=1);q[j][__builtin_popcount((unsigned)x)]++;int z=0;for(int i=0;i<n;i++)z=max(z,roof((x>>(n*i))&mask));maxroof[j][z]++;}cout<<"n="<<n<<" all="<<all<<" mutex="<<mu<<" new="<<new0<<"\n";for(int j=0;j<4;j++){cout<<"bound "<<j<<":";for(int k=0;k<4;k++)cout<<" "<<table[j][k];cout<<" | occ";for(int k=0;k<=20;k++)if(q[j][k])cout<<" "<<k<<":"<<q[j][k];cout<<" | roof";for(int k=0;k<=5;k++)if(maxroof[j][k])cout<<" "<<k<<":"<<maxroof[j][k];cout<<"\n";}cout<<flush;}}

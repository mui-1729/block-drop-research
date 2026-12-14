// g++ -O3 -std=c++17 verify_two_phase_epoch_exact.cpp -o /tmp/epoch_exact && /tmp/epoch_exact
#include <bits/stdc++.h>
using namespace std;
int n,mask;
struct M{int i,w,h;};vector<M> m[2];
int roof(int x){return x?32-__builtin_clz((unsigned)x):0;}
bool clear(int x){int a[5];for(int i=0;i<n;i++){a[i]=(x>>(n*i))&mask;if(a[i]&(a[i]>>1)&(a[i]>>2)&(a[i]>>3))return true;}for(int i=0;i+3<n;i++)if(a[i]&a[i+1]&a[i+2]&a[i+3])return true;return false;}
int move(int x,M a){int b=0;for(int i=a.i;i<a.i+a.w;i++)b=max(b,roof((x>>(n*i))&mask));if(b+a.h>n)return -1;int v=((1<<a.h)-1)<<b;for(int i=a.i;i<a.i+a.w;i++)x|=v<<(n*i);return x;}
vector<int8_t> mem[2];int depth(int x,int t){auto &z=mem[t][x];if(z>=0)return z;int d=0;for(auto a:m[t]){int y=move(x,a);if(y>=0&&!clear(y))d=max(d,1+depth(y,1-t));}return z=d;}
int main(){for(n=4;n<=5;n++){mask=(1<<n)-1;for(int t=0;t<2;t++){m[t].clear();for(int w=(t?2:1);w<=(t?3:2);w++)for(int i=0;i+w<=n;i++)m[t].push_back({i,w,4-w});mem[t].assign(1<<(n*n),-1);}long long cnt[2][10]={},tested=0;for(int x=0;x<(1<<(n*n));x++){if(n==5&&__builtin_popcount((unsigned)x)>5)continue;if(clear(x))continue;tested++;for(int t=0;t<2;t++){int d=depth(x,t);cnt[t][d]++;if(d>=(n==4?3:5)){cout<<n<<" exceptional "<<t<<" depth "<<d<<" B";for(int i=0;i<n;i++)cout<<" "<<((x>>(n*i))&mask);cout<<"\n";}}}cout<<"n="<<n<<" checked "<<tested<<"\n";for(int t=0;t<2;t++){cout<<t<<":";for(int d=0;d<7;d++)cout<<" "<<d<<"="<<cnt[t][d];cout<<"\n";}}}

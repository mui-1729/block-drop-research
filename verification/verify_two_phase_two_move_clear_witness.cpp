// g++ -O3 -std=c++17 verify_two_phase_two_move_clear_witness.cpp -o /tmp/witness && /tmp/witness
#include <bits/stdc++.h>
using namespace std;
struct M{int i,w,h;};
int n,mask;vector<M> ms;vector<int8_t> memo,alt[2];
int top(int a){return a?32-__builtin_clz(a):0;}
bool clear(int x){int a[5];for(int i=0;i<n;i++){a[i]=(x>>(n*i))&mask;if(a[i]&(a[i]>>1)&(a[i]>>2)&(a[i]>>3))return true;}for(int i=0;i+3<n;i++)if(a[i]&a[i+1]&a[i+2]&a[i+3])return true;return false;}
int move(int x,M m){int b=0;for(int i=m.i;i<m.i+m.w;i++)b=max(b,top((x>>(n*i))&mask));if(b+m.h>n)return -1;int a=((1<<m.h)-1)<<b;for(int i=m.i;i<m.i+m.w;i++)x|=a<<(n*i);return x;}
int dist(int x){auto &d=memo[x];if(d!=-1)return d;int best=99;for(auto m:ms){int y=move(x,m);if(y<0)continue;if(clear(y))return d=1;best=min(best,1+dist(y));}return d=min(best,99);}
bool altclear(int x,int t){auto &d=alt[t][x];if(d>=0)return d;for(auto m:ms){if((m.w==1&&t==1)||(m.w==3&&t==0))continue;int y=move(x,m);if(y<0)continue;if(clear(y)||altclear(y,1-t))return d=1;}return d=0;}
int dist2(int x){for(auto m:ms){int y=move(x,m);if(y>=0&&clear(y))return 1;}for(auto m:ms){int y=move(x,m);if(y<0)continue;for(auto p:ms){int z=move(y,p);if(z>=0&&clear(z))return 2;}}return 99;}
int main(){for(n=4;n<=5;n++){mask=(1<<n)-1;ms.clear();for(int w=1;w<=3;w++)for(int i=0;i+w<=n;i++)ms.push_back({i,w,4-w});memo.assign(1<<(n*n),-1);alt[0].assign(1<<(n*n),-1);alt[1].assign(1<<(n*n),-1);long long cnt[100]={},neither=0;for(int x=0;x<(1<<(n*n));x++){if(clear(x))continue;int d=dist(x);assert(d==dist2(x));cnt[d]++;if(d==2&&!altclear(x,0)&&!altclear(x,1))neither++;}cout<<n<<" "<<cnt[1]<<" "<<cnt[2]<<" "<<cnt[99]<<" alternating-neither "<<neither<<endl;}}

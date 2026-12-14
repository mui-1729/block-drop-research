// g++ -O3 -std=c++17 verify_two_phase_five_arbitrary_two_event_image.cpp -o /tmp/fivecascade_side
// /tmp/fivecascade_side > /tmp/fivecascade_side.txt
#include <bits/stdc++.h>
using namespace std;
int roof(int x){return x?32-__builtin_clz((unsigned)x):0;}
int event(int x){int a[5],d[5]={};for(int i=0;i<5;i++){a[i]=(x>>(5*i))&31;int v=a[i]&(a[i]>>1)&(a[i]>>2)&(a[i]>>3);d[i]=v|v<<1|v<<2|v<<3;}for(int i=0;i<2;i++){int v=a[i]&a[i+1]&a[i+2]&a[i+3];for(int j=i;j<i+4;j++)d[j]|=v;}int y=0;bool del=false;for(int i=0;i<5;i++){del|=d[i]!=0;y|=((1<<__builtin_popcount((unsigned)(a[i]&~d[i])))-1)<<(5*i);}return del?y:-1;}
int move(int x,int i,int w){int t=0;for(int j=i;j<i+w;j++)t=max(t,roof((x>>(5*j))&31));if(t+4-w>5)return -1;for(int j=i;j<i+w;j++)x|=(((1<<(4-w))-1)<<t)<<(5*j);return x;}
int encode(int x){int v=0;for(int i=0;i<5;i++)v|=__builtin_popcount((unsigned)((x>>(5*i))&31))<<(2*i);return v;}
int main(){long long nst=0,cnt[4]={};int bits[1024]={};int ex[1024][3]={};for(auto &a:ex)fill(a,a+3,-1);for(int x=0;x<(1<<25);x++){if(event(x)>=0)continue;nst++;for(int w=1;w<=3;w++)for(int i=0;i+w<=5;i++){int y=move(x,i,w);if(y<0)continue;int a=event(y);if(a<0)continue;int b=event(a);if(b<0)continue;cnt[w]++;int v=encode(b);bits[v]|=1<<(w-1);if(ex[v][0]==-1)ex[v][0]=x,ex[v][1]=i,ex[v][2]=w;}}cerr<<nst<<' '<<cnt[1]<<' '<<cnt[2]<<' '<<cnt[3]<<'\n';for(int v=0;v<1024;v++)if(ex[v][0]>=0){for(int i=0;i<5;i++)cout<<((v>>(2*i))&3);cout<<' '<<ex[v][0]<<' '<<ex[v][1]<<' '<<ex[v][2]<<" "<<bits[v]<<"\n";}}

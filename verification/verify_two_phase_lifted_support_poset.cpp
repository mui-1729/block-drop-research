// g++ -O3 -std=c++17 verify_two_phase_lifted_support_poset.cpp -o /tmp/poset && /tmp/poset
#include <bits/stdc++.h>
using namespace std;
int n,mask; struct Rect{int i,w,h,b,col,cells;};
int roof(int x){return x?32-__builtin_clz((unsigned)x):0;}
int land(int x,int i,int w){int t=0;for(int j=i;j<i+w;j++)t=max(t,roof((x>>(n*j))&mask));return t;}
int block(int i,int w,int h,int b){int a=((1<<h)-1)<<b,x=0;for(int j=i;j<i+w;j++)x|=a<<(n*j);return x;}
bool clear(int x){int a[5];for(int i=0;i<n;i++){a[i]=(x>>(n*i))&mask;if(a[i]&(a[i]>>1)&(a[i]>>2)&(a[i]>>3))return true;}for(int i=0;i+3<n;i++)if(a[i]&a[i+1]&a[i+2]&a[i+3])return true;return false;}
vector<Rect> lifted(int x){vector<Rect> out;for(int w=1;w<=3;w++)for(int i=0;i+w<=n;i++)for(int b=land(x,i,w);b+4-w<=n;b++){int a=block(i,w,4-w,b);if(clear(x|a))continue;out.push_back({i,w,4-w,b,w==1?1:w==3?2:3,a});}return out;}
bool touch(Rect a,Rect b){return a.i<b.i+b.w&&b.i<a.i+a.w;}
long long sets[7],ok[3][7],inputs;
void test(int B,vector<Rect>&v){int k=v.size(),full=(1<<k)-1;int pred[6]={};bool supported=true;for(int j=0;j<k;j++){bool s=v[j].b==land(B,v[j].i,v[j].w);for(int i=0;i<k;i++)if(i!=j&&touch(v[i],v[j])&&v[i].b+v[i].h<=v[j].b){pred[j]|=1<<i;if(v[i].b+v[i].h==v[j].b)s=true;}supported&=s;}sets[k]++;int board[64];board[0]=B;for(int m=1;m<=full;m++){int j=__builtin_ctz((unsigned)m);board[m]=board[m^(1<<j)]|v[j].cells;}for(int t=0;t<3;t++){bool d[64]={},e[64]={};d[0]=supported;e[0]=true;for(int m=0;m<=full;m++){int player=t==2?3:1<<((t+__builtin_popcount((unsigned)m))%2);for(int j=0;j<k;j++)if(!(m&(1<<j))&&(v[j].col&player)){if(d[m]&&!(pred[j]&~m))d[m|(1<<j)]=true;if(e[m]&&land(board[m],v[j].i,v[j].w)==v[j].b)e[m|(1<<j)]=true;}}assert(d[full]==e[full]);ok[t][k]+=d[full];}}
void enumerate(int B,const vector<Rect>&R,int start,int occupied,vector<Rect>&v){test(B,v);for(int i=start;i<(int)R.size();i++)if(!(occupied&R[i].cells)&&!clear(occupied|R[i].cells)){v.push_back(R[i]);enumerate(B,R,i+1,occupied|R[i].cells,v);v.pop_back();}}
void run(int B){if(clear(B))return;inputs++;auto R=lifted(B);vector<Rect> v;enumerate(B,R,0,B,v);}
int main(){for(n=4;n<=5;n++){mask=(1<<n)-1;memset(sets,0,sizeof sets);memset(ok,0,sizeof ok);inputs=0;if(n==4){for(int B=0;B<(1<<(n*n));B++)run(B);}else{run(0);for(int i=0;i<n*n;i++)run(1<<i);mt19937 rng(1729);for(int j=0;j<30000;j++)run(rng()&((1<<(n*n))-1));}cout<<"n="<<n<<" inputs="<<inputs<<"\n";for(int k=0;k<=6;k++)if(sets[k])cout<<"k="<<k<<" sets="<<sets[k]<<" L="<<ok[0][k]<<" R="<<ok[1][k]<<" any="<<ok[2][k]<<"\n";}}

// C++17. Exact reserve thresholds for the no-clear 7x7 partizan game.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
constexpr int N=1<<21;
vector<array<uint8_t,2>> need(N);
vector<uint8_t> win(N);
int main(){
 long long stats[9][4]={}, narrow=0, narrowReserve=0;
 for(int id=0;id<N;id++){
  int a[7];for(int i=0;i<7;i++)a[i]=(id>>(3*i))&7;
  int l=99,r=0;bool wl=false,wr=true;
  for(int k=1;k<=3;k++)for(int i=0;i+k<=7;i++){
   int m=*min_element(a+i,a+i+k)-(4-k);if(m<0)continue;
   int z=id;for(int j=i;j<i+k;j++)z+=(m-a[j])*(1<<(3*j));assert(z<id);
   if(k<3){l=min(l,int(need[z][1]));wl=wl||bool(win[z]&2);}
   if(k>1){r=max(r,int(need[z][0]));wr=wr&&bool(win[z]&1);}
  }
  l=min(l,r+1);need[id]={uint8_t(l),uint8_t(r)};win[id]=wl+2*wr;
  assert((l==0)==wl&&(r==0)==wr);
  int core=id,t=0,run=0,longest=0;
  for(int i=0;i<7;i++)if(a[i]){
   longest=max(longest,++run);
   if((i==0||!a[i-1])&&(i==6||!a[i+1])){t+=a[i]/3;core-=a[i]<<(3*i);}
  }else run=0;
  assert(l==max(0,int(need[core][0])-t));assert(r==max(0,int(need[core][1])-t));
  assert(t<=8);stats[t][win[id]]++;
  if(t>=2)assert(win[id]==3);
  if(longest<=2){narrow++;if(t){narrowReserve++;assert(win[id]==3);}}
 }
 for(int w=1;w<=7;w++){
  int l=0,r=0;for(int id=0;id<(1<<(3*w));id++){l=max(l,int(need[id][0]));r=max(r,int(need[id][1]));}
  cout<<"width "<<w<<" maximum thresholds "<<l<<","<<r<<"\n";
  assert(l==(w==1||w==2?1:w<=5?2:3));assert(r==(w==1?0:w==2?1:w<=5?2:3));
 }
 long long total=0;for(int t=2;t<=8;t++)total+=stats[t][3];assert(total==179787);
 assert(narrow==107409&&narrowReserve==73820);
 for(int t=0;t<=8;t++){cout<<"reserve "<<t<<" R,N,P,L ";for(auto n:stats[t])cout<<n<<" ";cout<<"\n";}
 cout<<"two or more reserves: "<<total<<" all L\n";
 cout<<"runs at most two columns: "<<narrow<<"; with reserve: "<<narrowReserve<<" all L\n";
}

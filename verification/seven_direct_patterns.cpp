// No-clear 7x7: cross-check the analytic private-column and edge-cut lemmas.
// The proof itself does not depend on this exhaustive cross-check.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
constexpr int N=1<<21;
vector<unsigned char> win(N);
int main(){
 long long iso2=0,private2=0,safeBoth=0,oneS=0,dual=0,trap=0,total[2]={},cert[2]={};
 for(int id=0;id<N;id++){
  int x[7];for(int i=0;i<7;i++)x[i]=(id>>(3*i))&7;
  bool L=false,R=true,sq=false;int protectedMask=0,t=0,isot=0;
  for(int i=0;i<7;i++)if(x[i]>=3){
   bool touch=false;
   for(int k=2;k<=3;k++)for(int j=max(0,i-k+1);j<=min(i,7-k);j++)
    if(*min_element(x+j,x+j+k)>=4-k)touch=true;
   if(!touch){protectedMask|=1<<i;t+=x[i]/3;}
   if((i==0||!x[i-1])&&(i==6||!x[i+1]))isot+=x[i]/3;
  }
  int a[7];copy(x,x+7,a);
  for(int i=0;i<7;i++)if(protectedMask>>i&1)a[i]=0;
  bool coreMove=false;int q=0,run=0;
  for(int i=0;i<7;i++){
   if(a[i]){run++;if(run%3==0)q++;}else run=0;
   if(a[i]>=3)coreMove=true;
   if(i<6&&min(a[i],a[i+1])>=2)sq=coreMove=true;
  }
  bool bl=t>q,br=bl;
  if(!sq){br=br||t>=q;bl=bl||(coreMove&&t>=q);}
  if(t>=2){private2++;assert(t>q);}
  if(isot>=2)iso2++;
  if(bl&&br)safeBoth++;
  if(t==1&&bl&&br)oneS++;
  for(int k=1;k<=3;k++)for(int i=0;i+k<=7;i++){
   int m=*min_element(x+i,x+i+k)-(4-k);if(m<0)continue;
   int z=id;for(int j=i;j<i+k;j++)z+=(m-x[j])*(1<<(3*j));
   assert(z<id);
   if(k<3)L|=bool(win[z]&2);
   if(k>1)R&=bool(win[z]&1);
  }
  win[id]=L+2*R;
  assert(!bl||L);assert(!br||R);
  if(x[0]>=6&&x[6]>=6&&x[1]==3&&x[5]==3){dual++;assert(L&&R);}
  auto cut=[](const int *a){
   return a[0]>=6&&(a[1]==3||min(a[1],a[2])==2||
     (a[1]==1&&(a[2]==3||min(a[2],a[3])==2)));
  };
  bool leftCut=cut(x);reverse(x,x+7);bool rightCut=cut(x);reverse(x,x+7);
  if(leftCut||rightCut){trap++;assert(L);}
  total[0]+=L;total[1]+=R;cert[0]+=bl;cert[1]+=br;
 }
 cout<<"isolated >=2 "<<iso2<<" protected >=2 "<<private2
     <<" safe both "<<safeBoth<<" with exactly one reserve "<<oneS<<"\n";
 cout<<"dual traps "<<dual<<" one-turn edge traps "<<trap<<"\n";
 cout<<"direct certified L/R turns "<<cert[0]<<","<<cert[1]
     <<" all wins "<<total[0]<<","<<total[1]<<"\n";
}
